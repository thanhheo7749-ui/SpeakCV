# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

import uuid
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from ..core.config import settings
from ..database import sql_models
from ..database.database import get_db
from ..utils.vnpay import VnPay
from .profile import get_current_user

router = APIRouter(
    prefix="/api/payment",
    tags=["Payment"],
)

PRO_CREDITS = 10000


@router.post("/instant-upgrade")
def instant_upgrade(
    db: Session = Depends(get_db),
    current_user: sql_models.User = Depends(get_current_user),
):
    if not settings.ENABLE_DEMO_UPGRADE:
        raise HTTPException(
            status_code=403,
            detail="Demo instant upgrade is disabled in this environment.",
        )

    user = db.query(sql_models.User).filter(sql_models.User.id == current_user.id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    was_pro = user.plan == "pro"
    user.plan = "pro"
    user.credits = max(user.credits or 0, PRO_CREDITS)

    if not was_pro:
        txn_log = sql_models.TransactionHistory(
            user_id=user.id,
            amount=PRO_CREDITS,
            transaction_type="upgrade_pro",
            note=f"Demo Sandbox Pro upgrade for {user.email}",
        )
        db.add(txn_log)

    db.commit()
    return {
        "status": "success",
        "message": "Nâng cấp gói Pro (Demo Sandbox) thành công!",
        "plan": user.plan,
        "credits": user.credits,
    }


@router.post("/create-url")
def create_payment_url(
    request: Request,
    db: Session = Depends(get_db),
    current_user: sql_models.User = Depends(get_current_user),
):
    if not settings.VNPAY_TMN_CODE or not settings.VNPAY_HASH_SECRET:
        raise HTTPException(
            status_code=400,
            detail="VNPay Sandbox is not configured on this server. Use Demo Sandbox upgrade instead.",
        )

    txn_ref = str(uuid.uuid4()).replace("-", "")
    amount = 99000

    transaction = sql_models.Transaction(
        user_id=current_user.id,
        amount=amount,
        txn_ref=txn_ref,
        status="pending",
    )
    db.add(transaction)
    db.commit()

    ip_address = request.client.host if request.client else "127.0.0.1"
    if request.headers.get("x-forwarded-for"):
        ip_address = request.headers.get("x-forwarded-for").split(",")[0].strip()

    vnp = VnPay(
        tmn_code=settings.VNPAY_TMN_CODE,
        secret_key=settings.VNPAY_HASH_SECRET,
        return_url=settings.VNPAY_RETURN_URL,
        vnpay_payment_url=settings.VNPAY_PAYMENT_URL,
    )

    payment_url = vnp.get_payment_url(
        order_id=txn_ref,
        amount=amount,
        order_desc=f"Thanh toan nang cap tai khoan SpeakCV cho {current_user.email}",
        ip_address=ip_address,
    )
    return {"url": payment_url}


@router.get("/vnpay-ipn")
def vnpay_ipn(request: Request, db: Session = Depends(get_db)):
    if not settings.VNPAY_TMN_CODE or not settings.VNPAY_HASH_SECRET:
        return {"RspCode": "99", "Message": "VNPay not configured"}

    vnp_params = dict(request.query_params)
    vnp = VnPay(
        tmn_code=settings.VNPAY_TMN_CODE,
        secret_key=settings.VNPAY_HASH_SECRET,
        return_url=settings.VNPAY_RETURN_URL,
        vnpay_payment_url=settings.VNPAY_PAYMENT_URL,
    )

    if vnp.validate_response(vnp_params):
        txn_ref = vnp_params.get("vnp_TxnRef")
        rsp_code = vnp_params.get("vnp_ResponseCode")

        transaction = db.query(sql_models.Transaction).filter(sql_models.Transaction.txn_ref == txn_ref).first()
        if transaction:
            if rsp_code == "00" and transaction.status == "pending":
                transaction.status = "success"
                user = db.query(sql_models.User).filter(sql_models.User.id == transaction.user_id).first()
                if user:
                    user.plan = "pro"
                    user.credits = max(user.credits or 0, PRO_CREDITS)
                    txn_log = sql_models.TransactionHistory(
                        user_id=user.id,
                        amount=PRO_CREDITS,
                        transaction_type="upgrade_pro",
                        note=f"Nâng cấp gói Pro (VNPAY) cho {user.email}",
                    )
                    db.add(txn_log)
                db.commit()
                return {"RspCode": "00", "Message": "Confirm Success"}
            if rsp_code != "00" and transaction.status == "pending":
                transaction.status = "failed"
                db.commit()
                return {"RspCode": "00", "Message": "Confirm Success (Failed Transaction Logging)"}
            return {"RspCode": "02", "Message": "Order already confirmed"}
        return {"RspCode": "01", "Message": "Order not found"}
    return {"RspCode": "97", "Message": "Invalid signature"}
