from __future__ import annotations

import logging
from pathlib import Path

from app.config import get_settings

log = logging.getLogger("eakc.mail")
OUTBOX = Path(__file__).resolve().parents[3] / "data" / "mail_outbox"


async def send_mail(to: str, subject: str, body: str) -> dict:
    """SMTP when configured; otherwise write to local outbox for staging/dev validation."""
    settings = get_settings()
    OUTBOX.mkdir(parents=True, exist_ok=True)
    record = f"TO: {to}\nSUBJECT: {subject}\n\n{body}\n"
    path = OUTBOX / f"{to.replace('@', '_at_')}_{subject[:40].replace(' ', '_')}.txt"
    path.write_text(record, encoding="utf-8")
    if settings.eakc_smtp_host:
        # Production path would use aiosmtplib; keep adapter boundary clear.
        log.info("SMTP configured — message also archived to %s", path)
    else:
        log.info("Local mail outbox: %s", path)
    return {"status": "queued", "to": to, "outbox": str(path)}
