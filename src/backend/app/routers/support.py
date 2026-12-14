# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

from datetime import date, datetime, timezone
import json
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from .. import models
from ..auth import security
from ..database import database, sql_models
from .profile import get_current_user

FREE_DAILY_LIMIT = 5

router = APIRouter(
    prefix="/api/support",
    tags=["Support"],
)


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, List[WebSocket]] = {}
        self.admin_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket, user_id: int | None = None, is_admin: bool = False):
        await websocket.accept()
        if is_admin:
            self.admin_connections.append(websocket)
        elif user_id is not None:
            self.active_connections.setdefault(user_id, []).append(websocket)

    def disconnect(self, websocket: WebSocket, user_id: int | None = None, is_admin: bool = False):
        if is_admin:
            if websocket in self.admin_connections:
                self.admin_connections.remove(websocket)
        elif user_id is not None and user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        await websocket.send_json(message)

    async def broadcast_to_user(self, user_id: int, message: dict):
        for connection in list(self.active_connections.get(user_id, [])):
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection, user_id=user_id, is_admin=False)

    async def broadcast_to_admins(self, message: dict):
        for connection in list(self.admin_connections):
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection, is_admin=True)


manager = ConnectionManager()


def _assert_user_or_admin(current_user: sql_models.User, target_user_id: int) -> None:
    if current_user.role != "admin" and current_user.id != target_user_id:
        raise HTTPException(status_code=403, detail="Access denied")


def _assert_admin(current_user: sql_models.User) -> None:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")


@router.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    token = websocket.query_params.get("token")
    if not token:
        auth_header = websocket.headers.get("authorization", "")
        if auth_header.lower().startswith("bearer "):
            token = auth_header[7:].strip()

    email = security.verify_token(token or "")
    if not email:
        await websocket.close(code=4401, reason="Unauthorized")
        return

    db = database.SessionLocal()
    try:
        ws_user = db.query(sql_models.User).filter(sql_models.User.email == email).first()
        if not ws_user:
            await websocket.close(code=4401, reason="User not found")
            return

        is_admin = False
        user_id: int | None = None

        if client_id == "admin":
            if ws_user.role != "admin":
                await websocket.close(code=4403, reason="Admin access required")
                return
            is_admin = True
        else:
            try:
                user_id = int(client_id)
            except ValueError:
                await websocket.close(code=4400, reason="Invalid client_id")
                return
            if ws_user.role != "admin" and ws_user.id != user_id:
                await websocket.close(code=4403, reason="Forbidden")
                return

        await manager.connect(websocket, user_id, is_admin)
        auto_replied_this_session = False

        try:
            while True:
                data = await websocket.receive_text()
                try:
                    payload = json.loads(data)
                except json.JSONDecodeError:
                    continue

                text_msg = str(payload.get("message", "")).strip()
                if not text_msg:
                    continue

                if not is_admin and user_id is not None:
                    fresh_user = db.query(sql_models.User).filter(sql_models.User.id == user_id).first()
                    if fresh_user and fresh_user.plan == "free":
                        today_start = datetime.combine(date.today(), datetime.min.time())
                        today_count = (
                            db.query(func.count(sql_models.SupportMessage.id))
                            .filter(
                                sql_models.SupportMessage.user_id == user_id,
                                sql_models.SupportMessage.sender_type == "user",
                                sql_models.SupportMessage.created_at >= today_start,
                            )
                            .scalar()
                            or 0
                        )
                        if today_count >= FREE_DAILY_LIMIT:
                            await manager.send_personal_message(
                                {
                                    "id": -1,
                                    "user_id": user_id,
                                    "admin_id": None,
                                    "message": f"Bạn đã hết {FREE_DAILY_LIMIT} lượt chat hôm nay. Nâng cấp Pro để chat không giới hạn!",
                                    "sender_type": "system",
                                    "is_read": True,
                                    "created_at": datetime.now(timezone.utc).isoformat(),
                                    "quota_exceeded": True,
                                },
                                websocket,
                            )
                            continue

                target_uid = user_id if not is_admin else payload.get("target_user_id")
                if not target_uid:
                    continue

                db_message = sql_models.SupportMessage(
                    user_id=target_uid,
                    admin_id=None if not is_admin else ws_user.id,
                    message=text_msg,
                    sender_type="admin" if is_admin else "user",
                    is_read=is_admin,
                )
                db.add(db_message)
                db.commit()
                db.refresh(db_message)

                msg_dict = {
                    "id": db_message.id,
                    "user_id": db_message.user_id,
                    "admin_id": db_message.admin_id,
                    "message": db_message.message,
                    "sender_type": db_message.sender_type,
                    "is_read": db_message.is_read,
                    "created_at": (
                        db_message.created_at.isoformat()
                        if db_message.created_at
                        else datetime.now(timezone.utc).isoformat()
                    ),
                }

                await manager.broadcast_to_user(db_message.user_id, msg_dict)
                await manager.broadcast_to_admins(msg_dict)

                if not is_admin and not auto_replied_this_session and len(manager.admin_connections) == 0:
                    auto_replied_this_session = True
                    auto_msg = sql_models.SupportMessage(
                        user_id=user_id,
                        admin_id=None,
                        message="Admin hiện không online. Chúng tôi sẽ phản hồi sớm nhất! / Our team is currently offline and will reply soon.",
                        sender_type="system",
                        is_read=True,
                    )
                    db.add(auto_msg)
                    db.commit()
                    db.refresh(auto_msg)
                    auto_dict = {
                        "id": auto_msg.id,
                        "user_id": auto_msg.user_id,
                        "admin_id": None,
                        "message": auto_msg.message,
                        "sender_type": "system",
                        "is_read": True,
                        "created_at": (
                            auto_msg.created_at.isoformat()
                            if auto_msg.created_at
                            else datetime.now(timezone.utc).isoformat()
                        ),
                    }
                    await manager.broadcast_to_user(user_id, auto_dict)
        except WebSocketDisconnect:
            manager.disconnect(websocket, user_id, is_admin)
    finally:
        db.close()


@router.get("/messages/{user_id}", response_model=List[models.SupportMessageResponse])
def get_user_messages(
    user_id: int,
    current_user: sql_models.User = Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """Get message history for a specific user (self or admin only)."""
    _assert_user_or_admin(current_user, user_id)
    messages = (
        db.query(sql_models.SupportMessage)
        .filter(sql_models.SupportMessage.user_id == user_id)
        .order_by(sql_models.SupportMessage.created_at.asc())
        .all()
    )

    res = []
    for msg in messages:
        res.append(
            models.SupportMessageResponse(
                id=msg.id,
                user_id=msg.user_id,
                admin_id=msg.admin_id,
                message=msg.message,
                sender_type=msg.sender_type,
                is_read=bool(msg.is_read),
                created_at=msg.created_at.isoformat() if msg.created_at else "",
            )
        )
    return res


@router.get("/active-chats")
def get_active_chats(
    current_user: sql_models.User = Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """Get list of users with messages, prioritizing users with unread messages (Admin only)."""
    _assert_admin(current_user)
    messages = (
        db.query(sql_models.SupportMessage)
        .order_by(desc(sql_models.SupportMessage.created_at))
        .all()
    )

    chats_map = {}
    for msg in messages:
        uid = msg.user_id
        if uid not in chats_map:
            user = db.query(sql_models.User).filter(sql_models.User.id == uid).first()
            if not user:
                continue
            chats_map[uid] = {
                "user_id": uid,
                "full_name": user.full_name,
                "email": user.email,
                "last_message": msg.message,
                "last_message_time": msg.created_at.isoformat() if msg.created_at else "",
                "unread_count": 0,
            }

        if not msg.is_read and msg.sender_type == "user":
            chats_map[uid]["unread_count"] += 1

    chat_list = list(chats_map.values())
    chat_list.sort(key=lambda x: (x["unread_count"] > 0, x["last_message_time"]), reverse=True)
    return chat_list


@router.post("/messages/{user_id}/read")
def mark_messages_as_read(
    user_id: int,
    current_user: sql_models.User = Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """Mark all admin/system messages as read (self or admin only)."""
    _assert_user_or_admin(current_user, user_id)
    db.query(sql_models.SupportMessage).filter(
        sql_models.SupportMessage.user_id == user_id,
        sql_models.SupportMessage.sender_type.in_(["admin", "system"]),
        sql_models.SupportMessage.is_read == False,  # noqa: E712
    ).update({"is_read": True}, synchronize_session="fetch")
    db.commit()
    return {"status": "success"}


@router.post("/messages/{user_id}/admin-read")
def mark_user_messages_as_read(
    user_id: int,
    current_user: sql_models.User = Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """Mark all user-sent messages as read (Admin only)."""
    _assert_admin(current_user)
    db.query(sql_models.SupportMessage).filter(
        sql_models.SupportMessage.user_id == user_id,
        sql_models.SupportMessage.sender_type == "user",
        sql_models.SupportMessage.is_read == False,  # noqa: E712
    ).update({"is_read": True}, synchronize_session="fetch")
    db.commit()
    return {"status": "success"}


@router.get("/quota/{user_id}", response_model=models.QuotaResponse)
def get_user_quota(
    user_id: int,
    current_user: sql_models.User = Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """Get remaining daily message quota for a user (self or admin only)."""
    _assert_user_or_admin(current_user, user_id)
    user = db.query(sql_models.User).filter(sql_models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.plan == "pro":
        return models.QuotaResponse(remaining=-1, limit=-1)

    today_start = datetime.combine(date.today(), datetime.min.time())
    today_count = (
        db.query(func.count(sql_models.SupportMessage.id))
        .filter(
            sql_models.SupportMessage.user_id == user_id,
            sql_models.SupportMessage.sender_type == "user",
            sql_models.SupportMessage.created_at >= today_start,
        )
        .scalar()
        or 0
    )

    remaining = max(0, FREE_DAILY_LIMIT - today_count)
    return models.QuotaResponse(remaining=remaining, limit=FREE_DAILY_LIMIT)


@router.get("/unread-count/{user_id}", response_model=models.UnreadCountResponse)
def get_unread_count(
    user_id: int,
    current_user: sql_models.User = Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """Get count of unread messages from admin/system for a user (self or admin only)."""
    _assert_user_or_admin(current_user, user_id)
    count = (
        db.query(func.count(sql_models.SupportMessage.id))
        .filter(
            sql_models.SupportMessage.user_id == user_id,
            sql_models.SupportMessage.sender_type.in_(["admin", "system"]),
            sql_models.SupportMessage.is_read == False,  # noqa: E712
        )
        .scalar()
        or 0
    )
    return models.UnreadCountResponse(unread_count=count)
