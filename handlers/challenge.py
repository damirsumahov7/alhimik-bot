import html
import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from database.db import get_session
from services.challenge import is_completed_today, pick_today_target
from services.game_engine import user_has_element

router = Router(name="challenge")
log = logging.getLogger(__name__)


def _esc(s):
    return html.escape(s or "", quote=False)


@router.message(Command("челлендж", "challenge", "daily"))
async def cmd_challenge(message: Message):
    uid = message.from_user.id
    async with get_session() as session:
        target = await pick_today_target(session)
        if target is None:
            await message.answer("Сегодня челленджа нет - база пуста. Странно.")
            return

        done = await is_completed_today(session, uid)
        already_have = await user_has_element(session, uid, target.id)

    if done:
        await message.answer(
            f"✅ Сегодняшний челлендж выполнен!\n\n"
            f"Цель была: {_esc(target.emoji)} <b>{_esc(target.title)}</b>.\n"
            f"<i>{_esc(target.description or '')}</i>\n\n"
            "Возвращайся завтра - будет новый.",
            parse_mode="HTML",
        )
        return

    if already_have:
        lines = [
            "<b>🎯 Челлендж дня</b>",
            "",
            f"Цель: {_esc(target.emoji)} <b>{_esc(target.title)}</b>",
            "",
            "У тебя этот элемент уже есть, но в челлендже идёт только сегодняшнее открытие. "
            "Открой его сегодня ещё раз - и будет засчитано.",
        ]
    else:
        descr = target.description or "что-то загадочное"
        lines = [
            "<b>🎯 Челлендж дня</b>",
            "",
            f"<i>Подсказка:</i> {_esc(descr)}",
            "",
            f"Уровень сложности: <b>{target.tier}</b>.",
            "Открой этот элемент до конца дня - и получишь отметку выполнения.",
        ]
    await message.answer("\n".join(lines), parse_mode="HTML")
