import html
import logging
import random

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy import select

from database.db import get_session
from database.models import Element, Recipe, UserElement
from services.api_client import wiki_summary

router = Router(name="hint")
log = logging.getLogger(__name__)


def _esc(s):
    return html.escape(s or "", quote=False)


async def _next_reachable(session, user_id):
    opened_q = select(UserElement.element_id).where(UserElement.user_id == user_id)
    opened_ids = set((await session.execute(opened_q)).scalars())

    if not opened_ids:
        return []

    rec_q = select(Recipe).where(
        Recipe.first_id.in_(opened_ids),
        Recipe.second_id.in_(opened_ids),
    )
    recipes = (await session.execute(rec_q)).scalars().all()

    next_ids = {r.result_id for r in recipes if r.result_id not in opened_ids}
    if not next_ids:
        return []

    els_q = select(Element).where(
        Element.id.in_(next_ids),
        Element.is_secret.is_(False),
    )
    return (await session.execute(els_q)).scalars().all()


@router.message(Command("подсказка", "hint"))
async def cmd_hint(message: Message):
    uid = message.from_user.id
    async with get_session() as session:
        reachable = list(await _next_reachable(session, uid))

    if not reachable:
        await message.answer(
            "Похоже, прямо сейчас открыть нечего - все следующие элементы либо "
            "уже у тебя, либо требуют ингредиентов, которых у тебя нет. "
            "Попробуй посмотреть /дерево [имя] на какой-нибудь элемент, "
            "чтобы понять цепочку."
        )
        return

    target = random.choice(reachable)
    wiki = await wiki_summary(target.title)

    parts = [
        "💡 <b>Подсказка</b>",
        "",
        f"Можешь прямо сейчас открыть: <b>{_esc(target.title)}</b> {target.emoji}",
    ]
    if target.description:
        parts.append(f"<i>{_esc(target.description)}</i>")
    if wiki:
        parts.append("")
        parts.append(f"<i>Из Wikipedia:</i> {_esc(wiki)}")
    parts.append("")
    parts.append("<i>Какие два элемента дают этот результат - думай сам.</i>")

    await message.answer("\n".join(parts), parse_mode="HTML")
