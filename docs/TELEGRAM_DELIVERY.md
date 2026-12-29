# Telegram briefing delivery

Review the briefing file first. Preview the exact message locally with

```powershell
.\.venv\Scripts\python.exe -m app.notifications.telegram briefing_preview.md
```

Once you approve the content and know the intended chat ID, send it with

```powershell
.\.venv\Scripts\python.exe -m app.notifications.telegram briefing_preview.md --chat-id YOUR_CHAT_ID --send
```

The command reads `TELEGRAM_BOT_TOKEN` from the local environment or `.env`. A private recipient must first start a conversation with the bot. The command sends one message and reports Telegram’s confirmation. It does not schedule delivery or automatically approve content. Briefings exceeding Telegram’s message limit must be shortened before sending.

To find a private chat ID, send `/start` to your bot in Telegram and run

```powershell
.\.venv\Scripts\python.exe -m app.notifications.telegram_chats
```

This lists IDs from pending bot updates without displaying message text. If the bot already uses a webhook, this command may not return updates.
