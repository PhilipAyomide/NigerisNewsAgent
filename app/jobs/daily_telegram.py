"""Generate and optionally deliver the daily internal briefing."""
import argparse
from datetime import datetime, timezone
import os

from app.briefing import WAT, group_reports
from app.collectors.all_sources import collect_enabled
from app.connections import load_local_env
from app.notifications.telegram import DeliveryError, send_message


def recipient_ids(value: str) -> list[str]:
    return list(dict.fromkeys(part.strip() for part in value.split(',') if part.strip()))


def deliver_to_recipients(token: str, ids: list[str], message: str) -> int:
    failures = 0
    for chat_id in ids:
        try:
            send_message(token, chat_id, message)
        except DeliveryError:
            failures += 1
    return failures


def telegram_digest(results: list[dict], now: datetime) -> str:
    if now.tzinfo is None:
        raise ValueError('Briefing time must include a timezone')
    groups = group_reports(results)
    if not groups:
        raise DeliveryError('No reports collected; no briefing sent')
    lines = [f'NigerisNewsAgent — {now.astimezone(WAT):%d %B %Y}',
             'Internal preview. Claims and Nigeria relevance require review.', '']
    omitted = 0
    for group in groups:
        entry = '\n'.join(f'{a["source"]}: {" ".join(a["title"].split())}\n{a["url"]}' for a in group)
        candidate = '\n'.join(lines + [entry, ''])
        if len(candidate.encode('utf-16-le')) // 2 > 3800:
            omitted += len(group)
            continue
        lines.extend([entry, ''])
    if omitted:
        lines.append(f'{omitted} report(s) omitted due to message length.')
    failed = [r['source'] for r in results if r['status'] == 'failed']
    if failed:
        lines.append('Collection failed: ' + ', '.join(failed))
    return '\n'.join(lines).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--send', action='store_true', help='Deliver to configured Telegram chats')
    args = parser.parse_args()
    load_local_env()
    ids = recipient_ids(os.environ.get('TELEGRAM_CHAT_ID', ''))
    if args.send and not (os.environ.get('TELEGRAM_BOT_TOKEN') and ids):
        print('Telegram token and chat ID must be configured. No message sent.')
        return 1
    try:
        message = telegram_digest(collect_enabled(), datetime.now(timezone.utc))
        if args.send:
            failures = deliver_to_recipients(os.environ['TELEGRAM_BOT_TOKEN'], ids, message)
            print(f'Telegram confirmed {len(ids) - failures} of {len(ids)} deliveries.')
            if failures:
                return 1
        else:
            print(message)
            print('\nPreview only. No message sent.')
    except DeliveryError as exc:
        print(f'Briefing failed: {exc}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
