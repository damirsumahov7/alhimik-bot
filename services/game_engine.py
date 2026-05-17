import logging
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from sqlalchemy import select, and_

from database.models import (
    Attempt,
    Element,
    Recipe,
    User,
    UserElement,
    normalize_pair,
)

log = logging.getLogger(__name__)


class ComboStatus(str, Enum):
    NEW = "new"
    REPEAT = "repeat"
    NO_RECIPE = "no_recipe"
    MISSING = "missing"
    UNKNOWN = "unknown"


@dataclass
class ComboResult:
    status: ComboStatus
    a: Optional[Element] = None
    b: Optional[Element] = None
    result: Optional[Element] = None
    missing_name: Optional[str] = None


def _norm(s):
    return s.strip().lower().replace("ё", "е")


async def find_element(session, raw_name):
    name = _norm(raw_name)
    if not name:
        return None

    found = (await session.execute(
        select(Element).where(Element.name == name)
    )).scalar_one_or_none()
    if found is not None:
        return found

    everyone = (await session.execute(select(Element))).scalars().all()
    for el in everyone:
        if _norm(el.name) == name:
            return el
    return None


async def user_has_element(session, user_id, element_id):
    q = select(UserElement).where(
        and_(UserElement.user_id == user_id, UserElement.element_id == element_id)
    )
    return (await session.execute(q)).scalar_one_or_none() is not None


async def get_user_elements(session, user_id):
    q = (
        select(Element)
        .join(UserElement, UserElement.element_id == Element.id)
        .where(UserElement.user_id == user_id)
        .order_by(Element.tier, Element.name)
    )
    return (await session.execute(q)).scalars().all()


async def count_user_elements(session, user_id):
    q = select(UserElement).where(UserElement.user_id == user_id)
    return len((await session.execute(q)).scalars().all())


async def count_total_elements(session):
    return len((await session.execute(select(Element))).scalars().all())


async def combine(session, user_id, name_a, name_b):
    a = await find_element(session, name_a)
    if a is None:
        return ComboResult(status=ComboStatus.UNKNOWN, missing_name=name_a)
    b = await find_element(session, name_b)
    if b is None:
        return ComboResult(status=ComboStatus.UNKNOWN, missing_name=name_b)

    if not await user_has_element(session, user_id, a.id):
        return ComboResult(status=ComboStatus.MISSING, a=a, b=b, missing_name=a.title)
    if a.id != b.id:
        if not await user_has_element(session, user_id, b.id):
            return ComboResult(status=ComboStatus.MISSING, a=a, b=b, missing_name=b.title)

    first_id, second_id = normalize_pair(a.id, b.id)
    recipe = (await session.execute(
        select(Recipe).where(
            and_(Recipe.first_id == first_id, Recipe.second_id == second_id)
        )
    )).scalar_one_or_none()

    user = await session.get(User, user_id)
    if user is None:
        log.error("Юзер %s не найден в БД, а пытается комбинировать", user_id)
        return ComboResult(status=ComboStatus.UNKNOWN, missing_name="user")

    user.total_attempts += 1

    if recipe is None:
        user.failed_attempts += 1
        session.add(Attempt(
            user_id=user_id,
            a_name=a.name,
            b_name=b.name,
            result_name=None,
            was_new=False,
            success=False,
        ))
        await session.commit()
        return ComboResult(status=ComboStatus.NO_RECIPE, a=a, b=b)

    result_el = await session.get(Element, recipe.result_id)
    already_have = await user_has_element(session, user_id, result_el.id)
    is_new = not already_have

    if is_new:
        session.add(UserElement(user_id=user_id, element_id=result_el.id))

    session.add(Attempt(
        user_id=user_id,
        a_name=a.name,
        b_name=b.name,
        result_name=result_el.name,
        was_new=is_new,
        success=True,
    ))
    await session.commit()

    return ComboResult(
        status=ComboStatus.NEW if is_new else ComboStatus.REPEAT,
        a=a, b=b, result=result_el,
    )
