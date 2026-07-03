"""
MCP-сервер "telegram-bridge".

Разворачивается на Render (можно на отдельном/втором аккаунте).
Предоставляет Claude один инструмент: send_telegram_message(chat, text),
который дергает HTTP-эндпоинт на твоём Heroku-юзерботе, а тот уже
реально шлёт сообщение через свой Telegram-клиент (Telethon/Pyrogram).

ENV переменные (задаются в Render -> Environment):
  HEROKU_BRIDGE_URL   - базовый URL твоего юзербота, напр.
                         https://heroku-susw.onrender.com
  BRIDGE_SECRET        - произвольный секрет, общий с юзерботом,
                         чтобы никто посторонний не мог слать сообщения
                         через твой бридж
  PORT                 - Render подставляет сам
"""

import os
import logging

import httpx
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("telegram-bridge-mcp")

HEROKU_BRIDGE_URL = os.environ.get("HEROKU_BRIDGE_URL", "").rstrip("/")
BRIDGE_SECRET = os.environ.get("BRIDGE_SECRET", "")

mcp = FastMCP(
    "telegram-bridge",
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 8000)),
)


@mcp.tool()
async def send_telegram_message(chat: str, text: str) -> str:
    """
    Отправить текстовое сообщение в Telegram через юзербота Heroku.

    Args:
        chat: username (@username), chat_id или номер телефона получателя,
              как их понимает клиент юзербота.
        text: текст сообщения.
    """
    if not HEROKU_BRIDGE_URL:
        return "Ошибка: на сервере не задан HEROKU_BRIDGE_URL."

    payload = {"chat": chat, "text": text}
    headers = {"Content-Type": "application/json"}
    if BRIDGE_SECRET:
        headers["X-Bridge-Secret"] = BRIDGE_SECRET

    async with httpx.AsyncClient(timeout=15) as client:
        try:
            resp = await client.post(
                f"{HEROKU_BRIDGE_URL}/send_message",
                json=payload,
                headers=headers,
            )
            resp.raise_for_status()
        except httpx.HTTPStatusError as e:
            logger.error("Bridge error %s: %s", e.response.status_code, e.response.text)
            return f"Ошибка: юзербот ответил {e.response.status_code}: {e.response.text}"
        except httpx.RequestError as e:
            logger.error("Bridge unreachable: %s", e)
            return f"Ошибка: не удалось достучаться до юзербота: {e}"

    return f"Сообщение отправлено в чат {chat}."


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
