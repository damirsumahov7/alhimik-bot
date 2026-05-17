import html
import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy import desc, select

from database.db import get_session
from database.models import Attempt

router = Router(name="history")
log = logging.getLogger(__name__)

LIMIT = 20


def _esc(s):
    return html.escape(s or "?", quote=False)


@router.message(Command("история", "history"))
async def cmd_history(message: Message):
    uid = message.from_user.id
    async with get_session() as session:
        q = (
            select(Attempt)
            .where(Attempt.user_id == uid)
            .order_by(desc(Attempt.id))
            .limit(LIMIT)
        )
        rows = (await session.execute(q)).scalars().all()

    if not rows:
        await message.answer("Пока ничего не пробовал. Попробуй смешать огонь и воду.")
        return

    lines = [f"<b>📜 Последние {len(rows)} попыток</b>", ""]
    for a in rows:
        when = a.created_at.strftime("%d.%m %H:%M")
        an = _esc(a.a_name)
        bn = _esc(a.b_name)
        if a.success:
            icon = "🆕" if a.was_new else "✅"
            rn = _esc(a.result_name)
            lines.append(f"{icon} <i>{when}</i>  {an} + {bn} = <b>{rn}</b>")
        else:
            lines.append(f"❌ <i>{when}</i>  {an} + {bn}")

    await message.answer("\n".join(lines), parse_mode="HTML")
