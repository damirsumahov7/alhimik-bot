import html
import logging

from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from sqlalchemy import func, select

from database.db import get_session
from database.models import UserElement
from services.api_client import wiki_summary
from services.game_engine import find_element

router = Router(name="encyclopedia")
log = logging.getLogger(__name__)


def _esc(s):
    return html.escape(s or "", quote=False)


@router.message(Command("энциклопедия", "wiki"))
async def cmd_wiki(message: Message, command: CommandObject):
    arg = (command.args or "").strip()
    if not arg:
        await message.answer(
            "Использование: <code>/энциклопедия [элемент]</code>\n"
            "Например: <code>/энциклопедия огонь</code>",
            parse_mode="HTML",
        )
        return

    async with get_session() as session:
        el = await find_element(session, arg)
        if el is None:
            await message.answer(
                f"Не знаю такого элемента: «{_esc(arg)}». Попробуй из /мои."
            )
            return

        cnt = (await session.execute(
            select(func.count(UserElement.id)).where(UserElement.element_id == el.id)
        )).scalar() or 0

        total_users = (await session.execute(
            select(func.count(UserElement.user_id.distinct()))
        )).scalar() or 0

    wiki = await wiki_summary(el.title)

    parts = [
        f"{_esc(el.emoji)} <b>{_esc(el.title)}</b>",
        "",
    ]
    if el.description:
        parts.append(f"<i>{_esc(el.description)}</i>")
        parts.append("")

    parts.append(f"Уровень сложности: <b>{el.tier}</b>")
    parts.append(f"Открыли игроков: <b>{cnt}</b>")
    if el.is_basic:
        parts.append("🌟 Это базовый элемент.")
    if el.is_secret:
        parts.append("🗝 Это секретный элемент.")

    if wiki:
        parts.append("")
        parts.append("<b>Из Wikipedia:</b>")
        parts.append(_esc(wiki))

    if total_users > 0 and cnt > 0:
        pct = 100 * cnt / total_users
        parts.append("")
        parts.append(
            f"<i>Это открыли {pct:.0f}% игроков из тех, кто хоть что-то открывал.</i>"
        )

    await message.answer("\n".join(parts), parse_mode="HTML")
