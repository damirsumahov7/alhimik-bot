from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from database.db import get_session
from services.achievements import list_all_achievements, list_user_achievements
from utils.format import format_achievements

router = Router(name="achievements")


@router.message(Command("достижения", "ach", "achievements"))
async def cmd_achievements(message: Message):
    uid = message.from_user.id
    async with get_session() as session:
        got = await list_user_achievements(session, uid)
        all_a = await list_all_achievements(session)
    await message.answer(format_achievements(got, all_a), parse_mode="HTML")
