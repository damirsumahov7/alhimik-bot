import json
import logging
from pathlib import Path

from sqlalchemy import select

from database.db import SessionLocal
from database.models import (
    Achievement,
    Element,
    Recipe,
    User,
    UserElement,
    normalize_pair,
)

log = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _load(name):
    with open(DATA_DIR / name, encoding="utf-8") as f:
        return json.load(f)


async def seed_all():
    await _seed_elements()
    await _seed_recipes()
    await _seed_achievements()


async def _seed_elements():
    raw = _load("elements.json")
    async with SessionLocal() as session:
        rows = (await session.execute(select(Element))).scalars()
        existing = {e.name: e for e in rows}
        added = 0
        for item in raw:
            name = item["name"]
            if name in existing:
                el = existing[name]
                el.title = item.get("title", name)
                el.emoji = item.get("emoji", "✨")
                el.description = item.get("description")
                el.tier = item.get("tier", el.tier)
                el.is_basic = item.get("is_basic", False)
                el.is_secret = item.get("is_secret", False)
                el.image_path = item.get("image_path")
            else:
                session.add(Element(
                    name=name,
                    title=item.get("title", name),
                    emoji=item.get("emoji", "✨"),
                    description=item.get("description"),
                    tier=item.get("tier", 0),
                    is_basic=item.get("is_basic", False),
                    is_secret=item.get("is_secret", False),
                    image_path=item.get("image_path"),
                ))
                added += 1
        await session.commit()
        log.info("Элементы: %d новых, в JSON всего %d", added, len(raw))


async def _seed_recipes():
    raw = _load("recipes.json")
    async with SessionLocal() as session:
        elems = {e.name: e for e in (await session.execute(select(Element))).scalars()}

        existing_pairs = set()
        for r in (await session.execute(select(Recipe))).scalars():
            existing_pairs.add((r.first_id, r.second_id))

        added = 0
        skipped = 0
        for rec in raw:
            a_name = rec["a"]
            b_name = rec["b"]
            res_name = rec["result"]
            if a_name not in elems or b_name not in elems or res_name not in elems:
                log.warning("Битый рецепт: %s + %s = %s",
                            a_name, b_name, res_name)
                skipped += 1
                continue
            a_id = elems[a_name].id
            b_id = elems[b_name].id
            res_id = elems[res_name].id
            pair = normalize_pair(a_id, b_id)
            if pair in existing_pairs:
                continue
            session.add(Recipe(first_id=pair[0], second_id=pair[1], result_id=res_id))
            existing_pairs.add(pair)
            added += 1

        await session.commit()
        log.info("Рецепты: %d новых, пропущено %d", added, skipped)


ACHIEVEMENTS_CATALOG = [
    ("first_steps", "Первые шаги", "Открой 10 элементов", "🌱"),
    ("alchemist", "Алхимик", "Открой 50 элементов", "⚗️"),
    ("master", "Магистр", "Открой 100 элементов", "🧙"),
    ("curious", "Любопытный", "Сделай 100 комбинаций", "🔬"),
    ("persistent", "Упрямец", "Получи 50 неудачных попыток", "💪"),
    ("lucky", "Везунчик", "Открой 3 элемента подряд без ошибок", "🍀"),
    ("secret_finder", "Знаток тайн", "Открой свой первый секретный элемент", "🗝️"),
    ("speedrun", "Спидранер", "Открой 20 элементов за час", "⚡"),
    ("collector", "Коллекционер", "Открой все базовые рецепты (1-й уровень)", "📚"),
    ("philosopher", "Философ", "Открой элемент «жизнь»", "🌿"),
    ("challenger", "Челленджер", "Выполни хотя бы один челлендж дня", "🎯"),
    ("daily_streak3", "Ученик дисциплины", "Выполни 3 челленджа дня", "🔥"),
]


async def _seed_achievements():
    async with SessionLocal() as session:
        codes = {a.code for a in (await session.execute(select(Achievement))).scalars()}
        for code, title, descr, emoji in ACHIEVEMENTS_CATALOG:
            if code in codes:
                continue
            session.add(Achievement(code=code, title=title, description=descr, emoji=emoji))
        await session.commit()


async def grant_basic_elements(user_id):
    async with SessionLocal() as session:
        already = (await session.execute(
            select(UserElement).where(UserElement.user_id == user_id)
        )).scalars().first()
        if already:
            return

        basics = (await session.execute(
            select(Element).where(Element.is_basic.is_(True))
        )).scalars().all()
        for b in basics:
            session.add(UserElement(user_id=user_id, element_id=b.id))
        await session.commit()


async def ensure_user(tg_id, username, first_name):
    async with SessionLocal() as session:
        user = await session.get(User, tg_id)
        if user is None:
            user = User(id=tg_id, username=username, first_name=first_name)
            session.add(user)
            await session.commit()
            await session.refresh(user)
            return user

        changed = False
        if user.username != username:
            user.username = username
            changed = True
        if user.first_name != first_name:
            user.first_name = first_name
            changed = True
        if changed:
            await session.commit()
        return user
