# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

import os
import subprocess
import sys


def run_server():
    os.environ["PYTHONIOENCODING"] = "utf-8"

    port = os.environ.get("PORT", "8000")
    host = "0.0.0.0"

    print(f"\n[+] Starting SpeakCV Backend Server at http://{host}:{port} ...")

    command = [
        sys.executable,
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        host,
        "--port",
        str(port),
    ]

    if not os.environ.get("PORT"):
        command.append("--reload")

    try:
        subprocess.run(command, check=True, cwd=".")
    except KeyboardInterrupt:
        print("\n[!] Backend server stopped.")
    except Exception as e:
        print(f"\n[!] Server error: {e}")


if __name__ == "__main__":
    run_server()
