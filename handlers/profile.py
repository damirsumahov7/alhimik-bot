import html
import logging
from collections import Counter
from datetime import datetime

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy import func, select

from database.db import get_session
from database.models import (
    DailyChallenge,
    User,
    UserAchievement,
    UserElement,
)

router = Router(name="profile")
log = logging.getLogger(__name__)

WEEKDAYS = ["понедельник", "вторник", "среда", "четверг",
            "пятница", "суббота", "воскресенье"]


def _esc(s):
    return html.escape(s or "", quote=False)


@router.message(Command("профиль", "profile", "me"))
async def cmd_profile(message: Message):
    uid = message.from_user.id
    async with get_session() as session:
        user = await session.get(User, uid)
        if user is None:
            await message.answer("Сначала /start.")
            return

        opened_cnt = (await session.execute(
            select(func.count(UserElement.id)).where(UserElement.user_id == uid)
        )).scalar() or 0

        ach_cnt = (await session.execute(
            select(func.count(UserAchievement.id)).where(UserAchievement.user_id == uid)
        )).scalar() or 0

        daily_cnt = (await session.execute(
            select(func.count(DailyChallenge.id)).where(DailyChallenge.user_id == uid)
        )).scalar() or 0

        open_times = (await session.execute(
            select(UserElement.opened_at).where(UserElement.user_id == uid)
        )).scalars().all()
        if open_times:
            wd_counter = Counter(t.weekday() for t in open_times)
            top_wd, _ = wd_counter.most_common(1)[0]
            fav_day = WEEKDAYS[top_wd]
        else:
            fav_day = "-"

        days_playing = max(1, (datetime.utcnow() - user.registered_at).days)

    name = _esc(user.first_name or user.username or "Алхимик")
    success = user.total_attempts - user.failed_attempts
    success_pct = (100 * success / user.total_attempts) if user.total_attempts > 0 else 0

    text = (
        f"<b>👤 Профиль</b>\n\n"
        f"<b>Имя:</b> {name}\n"
        f"<b>Зарегистрирован:</b> {user.registered_at.strftime('%d.%m.%Y')}\n"
        f"<b>В игре:</b> {days_playing} дн.\n\n"
        f"<b>Открыто элементов:</b> {opened_cnt}\n"
        f"<b>Попыток:</b> {user.total_attempts} "
        f"(удачных {success}, неудачных {user.failed_attempts})\n"
        f"<b>Процент успеха:</b> {success_pct:.1f}%\n\n"
        f"<b>Достижения:</b> {ach_cnt}\n"
        f"<b>Челленджей выполнено:</b> {daily_cnt}\n\n"
        f"<b>Любимый день для алхимии:</b> {fav_day}"
    )
    await message.answer(text, parse_mode="HTML")
