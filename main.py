# main.py — FastAPI server for Replit
# Receives POST from Watch-Dock.ps1 and sends Telegram alert

import os
import httpx
from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()

# Set these as Replit Secrets (Environment Variables)
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")


class TrailerClosed(BaseModel):
    door: int
    trailer: str = ""
    previous_status: str = ""
    route: str = ""
    timestamp: str = ""


async def send_telegram(message: str):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    async with httpx.AsyncClient() as client:
        await client.post(url, json={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "HTML",
        })


@app.post("/trailer-closed")
async def trailer_closed(data: TrailerClosed):
    ts = data.timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    message = (
        f"🚛 <b>Trailer Empty</b>\n"
        f"\n"
        f"<b>Door:</b> {data.door}\n"
        f"<b>Trailer:</b> {data.trailer or '(unknown)'}\n"
        f"<b>Route:</b> {data.route or '(none)'}\n"
        f"<b>Was:</b> {data.previous_status} → CLO\n"
        f"<b>Time:</b> {ts}"
    )

    await send_telegram(message)
    return {"status": "sent"}


@app.get("/health")
async def health():
    return {"status": "ok"}
