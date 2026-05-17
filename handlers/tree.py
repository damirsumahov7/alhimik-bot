import html
import logging

from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import BufferedInputFile, Message

from database.db import get_session
from services.game_engine import find_element
from services.tree_renderer import build_recipe_tree

router = Router(name="tree")
log = logging.getLogger(__name__)


def _esc(s):
    return html.escape(s or "", quote=False)


@router.message(Command("дерево", "tree"))
async def cmd_tree(message: Message, command: CommandObject):
    arg = (command.args or "").strip()
    if not arg:
        await message.answer(
            "Использование: <code>/дерево [элемент]</code>\n"
            "Например: <code>/дерево дракон</code>",
            parse_mode="HTML",
        )
        return

    uid = message.from_user.id
    async with get_session() as session:
        el = await find_element(session, arg)
        if el is None:
            await message.answer(f"Не знаю такого: «{_esc(arg)}».")
            return

        try:
            png = await build_recipe_tree(session, el.id, user_id=uid)
        except Exception as exc:
            log.exception("Не получилось нарисовать дерево: %s", exc)
            await message.answer("Не вышло нарисовать дерево, что-то сломалось.")
            return

    if png is None:
        await message.answer("Для этого элемента нет рецептов (видимо, базовый).")
        return

    await message.answer_photo(
        BufferedInputFile(png.read(), filename=f"tree_{el.name}.png"),
        caption=f"🌳 Дерево рецептов до {el.emoji} {el.title}",
    )
