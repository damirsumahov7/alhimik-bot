import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import BufferedInputFile, Message

from database.db import get_session
from database.models import User
from services.chart import build_openings_by_day, build_tier_pie
from services.game_engine import count_total_elements, count_user_elements
from utils.format import format_progress_bar

router = Router(name="stats")
log = logging.getLogger(__name__)


@router.message(Command("статистика", "stats"))
async def cmd_stats(message: Message):
    uid = message.from_user.id
    async with get_session() as session:
        user = await session.get(User, uid)
        opened = await count_user_elements(session, uid)
        total = await count_total_elements(session)

        if user is None:
            await message.answer("Сначала /start.")
            return

        bar = format_progress_bar(opened, total)
        pct = (100 * opened / total) if total else 0

        if user.total_attempts > 0:
            good = user.total_attempts - user.failed_attempts
            success_str = f"{(100 * good / user.total_attempts):.1f}%"
        else:
            success_str = "-"

        text = (
            "<b>📊 Статистика</b>\n\n"
            f"Открыто: <b>{opened}</b> из {total}  ({pct:.1f}%)\n"
            f"{bar}\n\n"
            f"Всего попыток: {user.total_attempts}\n"
            f"Неудачных: {user.failed_attempts}\n"
            f"Процент успеха: {success_str}"
        )
        await message.answer(text, parse_mode="HTML")

        try:
            png = await build_openings_by_day(session, uid)
            await message.answer_photo(
                BufferedInputFile(png.read(), filename="openings.png"),
                caption="Открытия по дням",
            )
        except Exception as e:
            log.warning("Не вышло нарисовать график открытий: %s", e)

        try:
            png = await build_tier_pie(session, uid)
            await message.answer_photo(
                BufferedInputFile(png.read(), filename="tiers.png"),
                caption="Распределение по уровням сложности",
            )
        except Exception as e:
            log.warning("Не вышло нарисовать pie: %s", e)
