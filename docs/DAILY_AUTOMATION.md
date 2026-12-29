# Daily Telegram automation

The GitHub Actions workflow runs at 07:00 UTC, which is 08:00 WAT. It collects the enabled feeds and sends one internal preview to the configured chat. The preview flags unverified claims and Nigeria relevance for review. It never publishes articles.

## Local preview

From the project folder, run `python -m app.jobs.daily_telegram`. This prints the message without sending it. The scheduled job stops if no reports are available. If one feed fails, the message identifies the failure.

## Activate on GitHub

1. Put the project in your GitHub repository and push the workflow on its default branch.
2. In the repository’s Actions secrets, add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` with the values for your bot and the intended private chat. Keep `.env` and the virtual environment out of the repository.
3. Open Actions → Daily Telegram briefing. Run the workflow manually with **Send** off to preview it. Turn **Send** on only when you intend to send a message.
4. Confirm a scheduled run and its Telegram receipt the following morning.

GitHub may delay scheduled runs. Re-running a sending job can send the briefing again. The workflow is not active until it is on the repository’s default branch and Actions is available. No deployment has been performed from this workspace.
