import logging
from datetime import datetime

from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from sqlalchemy import delete

from database.db import get_session
from database.models import Attempt, User, UserAchievement, UserElement
from database.seed import ensure_user, grant_basic_elements
from services.api_client import number_trivia

router = Router(name="start")
log = logging.getLogger(__name__)


WELCOME = (
    "👋 Привет, <b>{name}</b>!\n\n"
    "Я - бот <b>«Алхимик слов»</b>. Это игра, в которой ты смешиваешь "
    "элементы и открываешь новые. Начни с четырёх первоэлементов - "
    "🔥 огонь, 💧 вода, 🌍 земля, 💨 воздух - и попробуй до чего-нибудь "
    "докопаться.\n\n"
    "Можно тыкать кнопки в лаборатории или писать мне текстом:\n"
    "<code>огонь + вода</code>\n\n"
    "<b>Основное:</b>\n"
    "/лаборатория - открыть инвентарь и смешивать\n"
    "/подсказка - что попробовать дальше\n"
    "/статистика - графики и цифры\n"
    "/достижения - ачивки\n"
    "\n"
    "<b>Прокачка:</b>\n"
    "/челлендж - задание дня\n"
    "/лидерборд - рейтинги игроков\n"
    "/история - твои последние попытки\n"
    "/профиль - твоя карточка\n"
    "\n"
    "<b>Энциклопедия:</b>\n"
    "/энциклопедия [имя] - карточка элемента\n"
    "/найти [имя] - что ещё можно открыть с этим элементом\n"
    "/дерево [имя] - дерево рецептов до элемента\n"
    "\n"
    "/сброс - начать заново\n"
    "\n"
    "<i>Меня можно вызывать inline: в любом чате напиши "
    "@имя_бота огонь - покажу карточки.</i>"
)


HELP_TEXT = (
    "<b>Как играть</b>\n\n"
    "Я понимаю запросы вида:\n"
    "- <code>огонь + вода</code>\n"
    "- <code>огонь и вода</code>\n"
    "- <code>смешать огонь вода</code>\n\n"
    "Можно смешивать два одинаковых элемента - иногда что-то получается "
    "(например, <code>огонь + огонь</code>).\n\n"
    "Удобнее всего тыкать кнопки в лаборатории - она открывается сама "
    "после каждого открытия. Совсем застрял - /подсказка предложит, "
    "что попробовать дальше. /дерево [имя] нарисует, как добраться "
    "до конкретного элемента.\n\n"
    "Не забывай про /челлендж - каждый день новая цель и +ачивка за выполнение."
)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    u = message.from_user
    await ensure_user(u.id, u.username, u.first_name)
    await grant_basic_elements(u.id)

    name = u.first_name or u.username or "алхимик"
    await message.answer(WELCOME.format(name=name), parse_mode="HTML")

    day = datetime.utcnow().timetuple().tm_yday
    trivia = await number_trivia(day)
    if trivia:
        await message.answer(
            f"📅 Сегодня {day}-й день года. <i>Кстати: {trivia}</i>",
            parse_mode="HTML",
        )

    from handlers.game import open_lab
    await open_lab(message, state, u.id)


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(HELP_TEXT, parse_mode="HTML")


@router.message(Command("сброс", "reset"))
async def cmd_reset(message: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🗑 Да, сбросить", callback_data="reset:yes"),
        InlineKeyboardButton(text="✖ Отмена", callback_data="reset:no"),
    ]])
    await message.answer(
        "⚠️ <b>Точно сбросить весь прогресс?</b>\n\n"
        "Будут удалены все твои открытия, попытки, ачивки и челленджи. "
        "Останешься с четырьмя базовыми элементами.",
        reply_markup=kb,
        parse_mode="HTML",
    )


@router.callback_query(lambda c: c.data and c.data.startswith("reset:"))
async def cb_reset(call):
    action = call.data.split(":", 1)[1]
    if action == "no":
        await call.message.edit_text("Окей, ничего не трогаю.")
        await call.answer()
        return

    uid = call.from_user.id
    async with get_session() as session:
        await session.execute(delete(UserElement).where(UserElement.user_id == uid))
        await session.execute(delete(Attempt).where(Attempt.user_id == uid))
        await session.execute(delete(UserAchievement).where(UserAchievement.user_id == uid))
        u = await session.get(User, uid)
        if u is not None:
            u.total_attempts = 0
            u.failed_attempts = 0
        await session.commit()

    await grant_basic_elements(uid)
    await call.message.edit_text(
        "🔄 Прогресс сброшен. У тебя снова только четыре стихии. Удачи!"
    )
    await call.answer()
