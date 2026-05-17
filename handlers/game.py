import logging

from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from database.db import get_session
from database.seed import ensure_user
from services.achievements import check_and_grant
from services.challenge import maybe_complete
from services.game_engine import ComboStatus, combine, get_user_elements
from utils.format import format_combo_result, format_new_achievement
from utils.parser import looks_like_combo_attempt, parse_combo

router = Router(name="game")
log = logging.getLogger(__name__)

LAB_PAGE_SIZE = 12


class LabState(StatesGroup):
    choosing_first = State()
    choosing_second = State()


@router.message(F.text & ~F.text.startswith("/"))
async def text_combo(message: Message, state: FSMContext):
    text = message.text or ""
    u = message.from_user
    await ensure_user(u.id, u.username, u.first_name)

    if not looks_like_combo_attempt(text):
        await message.answer(
            "Я жду что-то вроде «огонь + вода». Удобнее тыкать кнопки 👇"
        )
        await open_lab(message, state, u.id)
        return

    parsed = parse_combo(text)
    if not parsed:
        await message.answer("Не понял. Напиши два слова через «+».")
        await open_lab(message, state, u.id)
        return

    a, b = parsed

    async with get_session() as session:
        result = await combine(session, u.id, a, b)
        was_challenge = False
        challenge_el = None
        if result.status == ComboStatus.NEW and result.result is not None:
            was_challenge, challenge_el = await maybe_complete(
                session, u.id, result.result.id
            )
        new_ach = []
        if result.status in (ComboStatus.NEW, ComboStatus.REPEAT):
            new_ach = await check_and_grant(session, u.id)

    share_kb = None
    if result.status == ComboStatus.NEW and result.result is not None:
        share_kb = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(
                text="📤 Поделиться открытием",
                switch_inline_query=result.result.title,
            ),
        ]])
    await message.answer(
        format_combo_result(result), parse_mode="HTML", reply_markup=share_kb,
    )
    if was_challenge and challenge_el is not None:
        await message.answer(
            f"🎯 <b>Челлендж дня выполнен!</b>\n"
            f"Это был {challenge_el.emoji} <b>{challenge_el.title}</b>.",
            parse_mode="HTML",
        )
    for ach in new_ach:
        await message.answer(format_new_achievement(ach), parse_mode="HTML")

    await open_lab(
        message, state, u.id,
        intro="🧪 Дальше? Выбери первый элемент (или просто пиши текстом):",
    )


def _build_keyboard(items, page, prefix):
    pages = (len(items) + LAB_PAGE_SIZE - 1) // LAB_PAGE_SIZE
    page = max(0, min(page, max(pages - 1, 0)))
    chunk = items[page * LAB_PAGE_SIZE: page * LAB_PAGE_SIZE + LAB_PAGE_SIZE]

    rows = []
    row = []
    for e in chunk:
        row.append(InlineKeyboardButton(
            text=f"{e.emoji} {e.title}",
            callback_data=f"{prefix}:pick:{e.id}",
        ))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)

    if pages > 1:
        rows.append([
            InlineKeyboardButton(text="◀", callback_data=f"{prefix}:page:{page - 1}"),
            InlineKeyboardButton(text=f"{page + 1}/{pages}", callback_data=f"{prefix}:noop"),
            InlineKeyboardButton(text="▶", callback_data=f"{prefix}:page:{page + 1}"),
        ])

    rows.append([InlineKeyboardButton(text="✖ Отмена", callback_data=f"{prefix}:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def open_lab(target_message: Message, state: FSMContext, user_id: int,
                   intro: str = "🧪 <b>Лаборатория.</b> Выбери первый элемент:"):
    async with get_session() as session:
        elements = list(await get_user_elements(session, user_id))

    if not elements:
        await target_message.answer(
            "У тебя пока пусто. Нажми /start, я выдам базовые элементы."
        )
        return

    await state.set_state(LabState.choosing_first)
    await state.update_data(page=0, first_id=None)
    kb = _build_keyboard(elements, 0, "lab1")
    await target_message.answer(intro, reply_markup=kb, parse_mode="HTML")


@router.message(Command("лаборатория", "lab"))
async def cmd_lab(message: Message, state: FSMContext):
    u = message.from_user
    await ensure_user(u.id, u.username, u.first_name)
    await open_lab(message, state, u.id)


@router.callback_query(F.data.startswith("lab1:"), StateFilter(LabState.choosing_first))
async def lab_first(call: CallbackQuery, state: FSMContext):
    parts = call.data.split(":")
    action = parts[1]
    u = call.from_user

    if action == "cancel":
        await state.clear()
        await call.message.edit_text("Отменил.")
        await call.answer()
        return
    if action == "noop":
        await call.answer()
        return

    async with get_session() as session:
        elements = list(await get_user_elements(session, u.id))

    if action == "page":
        page = int(parts[2])
        await state.update_data(page=page)
        kb = _build_keyboard(elements, page, "lab1")
        await call.message.edit_reply_markup(reply_markup=kb)
        await call.answer()
        return

    if action == "pick":
        first_id = int(parts[2])
        await state.update_data(first_id=first_id)
        await state.set_state(LabState.choosing_second)

        first = next((e for e in elements if e.id == first_id), None)
        if first is None:
            await call.answer("Этого элемента у тебя нет.")
            return

        kb = _build_keyboard(elements, 0, "lab2")
        await call.message.edit_text(
            f"🧪 Первый: {first.emoji} <b>{first.title}</b>\n\nТеперь выбери второй:",
            reply_markup=kb,
            parse_mode="HTML",
        )
        await call.answer()


@router.callback_query(F.data.startswith("lab2:"), StateFilter(LabState.choosing_second))
async def lab_second(call: CallbackQuery, state: FSMContext):
    parts = call.data.split(":")
    action = parts[1]
    u = call.from_user

    if action == "cancel":
        await state.clear()
        await call.message.edit_text("Отменил.")
        await call.answer()
        return
    if action == "noop":
        await call.answer()
        return

    async with get_session() as session:
        elements = list(await get_user_elements(session, u.id))

    if action == "page":
        page = int(parts[2])
        await state.update_data(page=page)
        kb = _build_keyboard(elements, page, "lab2")
        await call.message.edit_reply_markup(reply_markup=kb)
        await call.answer()
        return

    if action == "pick":
        second_id = int(parts[2])
        data = await state.get_data()
        first_id = data.get("first_id")
        if first_id is None:
            await state.clear()
            await call.message.edit_text("Что-то пошло не так. Начни заново - /лаборатория.")
            await call.answer()
            return

        first = next((e for e in elements if e.id == first_id), None)
        second = next((e for e in elements if e.id == second_id), None)
        if first is None or second is None:
            await state.clear()
            await call.answer("Элементы потерялись, начни заново.")
            return

        async with get_session() as session:
            result = await combine(session, u.id, first.name, second.name)
            was_challenge = False
            challenge_el = None
            if result.status == ComboStatus.NEW and result.result is not None:
                was_challenge, challenge_el = await maybe_complete(
                    session, u.id, result.result.id
                )
            new_ach = []
            if result.status in (ComboStatus.NEW, ComboStatus.REPEAT):
                new_ach = await check_and_grant(session, u.id)

        share_kb = None
        if result.status == ComboStatus.NEW and result.result is not None:
            share_kb = InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(
                    text="📤 Поделиться открытием",
                    switch_inline_query=result.result.title,
                ),
            ]])
        await call.message.edit_text(
            format_combo_result(result),
            parse_mode="HTML",
            reply_markup=share_kb,
        )
        if was_challenge and challenge_el is not None:
            await call.message.answer(
                f"🎯 <b>Челлендж дня выполнен!</b>\n"
                f"Это был {challenge_el.emoji} <b>{challenge_el.title}</b>.",
                parse_mode="HTML",
            )
        for ach in new_ach:
            await call.message.answer(format_new_achievement(ach), parse_mode="HTML")

        await open_lab(
            call.message, state, u.id,
            intro="🧪 Что смешиваем дальше? Выбери первый элемент:",
        )
        await call.answer()
