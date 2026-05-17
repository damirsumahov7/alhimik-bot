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
from services.leaderboard import (
    top_by_accuracy,
    top_by_attempts,
    top_by_openings,
)

router = Router(name="leaderboard")
log = logging.getLogger(__name__)

_MODES = ("openings", "attempts", "accuracy")
_LABELS = {
    "openings": "Открытия",
    "attempts": "Попытки",
    "accuracy": "Точность",
}


def _name(username, first_name, uid):
    if username:
        return f"@{username}"
    if first_name:
        return first_name
    return f"id{uid}"


def _kb(active):
    buttons = []
    for m in _MODES:
        label = _LABELS[m]
        if m == active:
            label = f"• {label}"
        buttons.append(InlineKeyboardButton(text=label, callback_data=f"lb:{m}"))
    return InlineKeyboardMarkup(inline_keyboard=[buttons])


def _format_openings(rows):
    if not rows:
        return "Пока никто не играл."
    lines = [
        "<b>🏆 Лидерборд - Открытия</b>",
        "<i>Сколько уникальных элементов открыл игрок.</i>",
        "",
    ]
    for i, (uid, username, first_name, opened) in enumerate(rows, start=1):
        marker = ["🥇", "🥈", "🥉"][i - 1] if i <= 3 else f" {i}."
        lines.append(
            f"{marker} <b>{_name(username, first_name, uid)}</b> - {opened} элементов"
        )
    return "\n".join(lines)


def _format_attempts(rows):
    if not rows:
        return "Пока никто не пробовал."
    lines = [
        "<b>🏆 Лидерборд - Попытки</b>",
        "<i>Сколько раз игрок пытался смешать элементы.</i>",
        "",
    ]
    for i, (uid, username, first_name, attempts) in enumerate(rows, start=1):
        marker = ["🥇", "🥈", "🥉"][i - 1] if i <= 3 else f" {i}."
        lines.append(
            f"{marker} <b>{_name(username, first_name, uid)}</b> - {attempts} попыток"
        )
    return "\n".join(lines)


def _format_accuracy(rows):
    if not rows:
        return (
            "<b>🏆 Лидерборд - Точность</b>\n\n"
            "Пока в рейтинге никого нет. В него попадают только те, у кого "
            "хотя бы 30 попыток смешивания - иначе один удачный угадай давал "
            "бы 100% точности."
        )
    lines = [
        "<b>🏆 Лидерборд - Точность</b>",
        "<i>Сколько процентов попыток заканчиваются успешным открытием. "
        "В рейтинг попадают игроки, сделавшие минимум 30 попыток.</i>",
        "",
    ]
    for i, (uid, username, first_name, acc, total) in enumerate(rows, start=1):
        marker = ["🥇", "🥈", "🥉"][i - 1] if i <= 3 else f" {i}."
        lines.append(
            f"{marker} <b>{_name(username, first_name, uid)}</b> - "
            f"{acc * 100:.1f}% (из {total} попыток)"
        )
    return "\n".join(lines)


_RENDERS = {
    "openings": (_format_openings, top_by_openings),
    "attempts": (_format_attempts, top_by_attempts),
    "accuracy": (_format_accuracy, top_by_accuracy),
}


async def _render(mode, session):
    fmt, fetch = _RENDERS[mode]
    rows = await fetch(session)
    return fmt(rows)


@router.message(Command("лидерборд", "leaderboard", "top"))
async def cmd_leaderboard(message: Message):
    async with get_session() as session:
        text = await _render("openings", session)
    await message.answer(text, reply_markup=_kb("openings"), parse_mode="HTML")


@router.callback_query(F.data.startswith("lb:"))
async def lb_switch(call: CallbackQuery):
    mode = call.data.split(":", 1)[1]
    if mode not in _MODES:
        await call.answer()
        return

    async with get_session() as session:
        text = await _render(mode, session)
    await call.message.edit_text(text, reply_markup=_kb(mode), parse_mode="HTML")
    await call.answer()
