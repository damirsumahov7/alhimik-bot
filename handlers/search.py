import html
import logging

from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from sqlalchemy import or_, select

from database.db import get_session
from database.models import Element, Recipe, UserElement
from services.game_engine import find_element

router = Router(name="search")
log = logging.getLogger(__name__)


def _esc(s):
    return html.escape(s or "", quote=False)


@router.message(Command("найти", "search"))
async def cmd_search(message: Message, command: CommandObject):
    arg = (command.args or "").strip()
    if not arg:
        await message.answer(
            "Использование: <code>/найти [элемент]</code>\n"
            "Покажу комбинации с этим элементом, где оба ингредиента у тебя уже есть.",
            parse_mode="HTML",
        )
        return

    uid = message.from_user.id
    async with get_session() as session:
        el = await find_element(session, arg)
        if el is None:
            await message.answer(f"Не знаю такого: «{_esc(arg)}».")
            return

        q = select(Recipe).where(
            or_(Recipe.first_id == el.id, Recipe.second_id == el.id)
        )
        recipes = (await session.execute(q)).scalars().all()

        opened_q = select(UserElement.element_id).where(UserElement.user_id == uid)
        opened_ids = set((await session.execute(opened_q)).scalars())

        usable = []
        for r in recipes:
            if (r.first_id in opened_ids and r.second_id in opened_ids
                    and r.result_id not in opened_ids):
                usable.append(r)

        if not usable:
            await message.answer(
                f"С {el.emoji} <b>{_esc(el.title)}</b> прямо сейчас открыть нечего "
                "(либо ты уже открыл всё доступное, либо не хватает других ингредиентов).",
                parse_mode="HTML",
            )
            return

        all_ids = set()
        for r in usable:
            all_ids.update([r.first_id, r.second_id])
        elems_q = select(Element).where(Element.id.in_(all_ids))
        by_id = {e.id: e for e in (await session.execute(elems_q)).scalars()}

    lines = [
        f"<b>🔎 Что можно открыть со связкой "
        f"{el.emoji} {_esc(el.title)}</b>", "",
    ]
    for r in usable[:30]:
        a = by_id[r.first_id]
        b = by_id[r.second_id]
        lines.append(
            f"{a.emoji} {_esc(a.title)} + {b.emoji} {_esc(b.title)} "
            f"= ❓ <i>новое</i>"
        )

    if len(usable) > 30:
        lines.append(f"\n<i>... и ещё {len(usable) - 30} рецептов</i>")

    await message.answer("\n".join(lines), parse_mode="HTML")
