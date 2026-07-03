# telegram-bridge-mcp

Позволяет мне (Claude) отправлять сообщения в Telegram от твоего имени
через твоего юзербота Heroku, вызывая инструмент `send_telegram_message`.

Схема:

```
Claude (chat) --MCP--> telegram-bridge-mcp (Render, 2й аккаунт)
                              |
                              | HTTP POST /send_message
                              v
                    Heroku userbot (aiohttp, Render, основной аккаунт)
                              |
                              v
                          Telegram
```

## 1. Создаёшь репозиторий на GitHub

Кидаешь туда `server.py`, `requirements.txt`, `Procfile` из этой папки.
(`heroku_side_bridge.py` НЕ сюда — он идёт в твой основной репозиторий
`Sabackeny/Heroku`.)

## 2. Деплой на Render (второй аккаунт)

- New -> Web Service -> подключаешь новый репозиторий
- Runtime: Python 3
- Build command: `pip install -r requirements.txt`
- Start command: `python server.py`
- Environment variables:
  - `HEROKU_BRIDGE_URL` = `https://heroku-susw.onrender.com` (твой основной сервис)
  - `BRIDGE_SECRET` = любая длинная случайная строка, придумай сам

После деплоя у тебя будет URL вида `https://telegram-bridge-mcp.onrender.com`.
MCP endpoint будет на `https://telegram-bridge-mcp.onrender.com/mcp`
(FastMCP со streamable-http сам вешает роут `/mcp`).

## 3. Встраиваешь heroku_side_bridge.py в основной юзербот

В репозитории `Sabackeny/Heroku`:

- копируешь `heroku_side_bridge.py` в проект
- находишь место, где создаётся aiohttp `Web` и где уже есть
  активный `TelegramClient` (см. комментарий в файле — раньше
  ты искал это место для `claude_bridge.py`)
- вызываешь `setup_bridge_routes(app, client)`
- в Environment на Render (основной сервис) добавляешь тот же
  `BRIDGE_SECRET`, что и в п.2
- редеплоишь основной сервис

## 4. Подключаешь коннектор в Claude.ai

Settings -> Connectors -> Add custom connector -> вставляешь URL
`https://telegram-bridge-mcp.onrender.com/mcp`.

После этого в чате со мной появится инструмент `send_telegram_message`.
Я буду спрашивать подтверждение перед каждой реальной отправкой.
