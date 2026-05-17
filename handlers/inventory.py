import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from database.db import get_session
from services.game_engine import get_user_elements
from utils.format import format_inventory_page

router = Router(name="inventory")
log = logging.getLogger(__name__)


def _nav(page, pages):
    if pages <= 1:
        return InlineKeyboardMarkup(inline_keyboard=[])
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="◀", callback_data=f"inv:{page - 1}"),
        InlineKeyboardButton(text=f"{page + 1}/{pages}", callback_data="inv:noop"),
        InlineKeyboardButton(text="▶", callback_data=f"inv:{page + 1}"),
    ]])


@router.message(Command("мои", "инвентарь", "inv"))
async def cmd_inventory(message: Message):
    uid = message.from_user.id
    async with get_session() as session:
        items = list(await get_user_elements(session, uid))

    text, pages = format_inventory_page(items, page=0)
    await message.answer(text, reply_markup=_nav(0, pages), parse_mode="HTML")


@router.callback_query(F.data.startswith("inv:"))
async def inv_page(call: CallbackQuery):
    arg = call.data.split(":")[1]
    if arg == "noop":
        await call.answer()
        return
    try:
        page = int(arg)
    except ValueError:
        await call.answer()
        return

    uid = call.from_user.id
    async with get_session() as session:
        items = list(await get_user_elements(session, uid))
    text, pages = format_inventory_page(items, page=page)
    await call.message.edit_text(
        text, reply_markup=_nav(min(page, pages - 1), pages), parse_mode="HTML",
    )
    await call.answer()
