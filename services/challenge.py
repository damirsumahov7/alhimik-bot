import logging
import random
from datetime import date

from sqlalchemy import select

from database.models import DailyChallenge, Element

log = logging.getLogger(__name__)


def today_str(d=None):
    return (d or date.today()).strftime("%Y-%m-%d")


async def pick_today_target(session, d=None):
    q = select(Element).where(
        Element.is_secret.is_(False),
        Element.is_basic.is_(False),
    )
    elems = (await session.execute(q)).scalars().all()
    if not elems:
        return None

    elems = sorted(elems, key=lambda e: e.id)
    rng = random.Random(today_str(d))
    return rng.choice(elems)


async def is_completed_today(session, user_id, d=None):
    q = (
        select(DailyChallenge)
        .where(
            DailyChallenge.user_id == user_id,
            DailyChallenge.date_str == today_str(d),
        )
    )
    return (await session.execute(q)).scalar_one_or_none() is not None


async def mark_completed(session, user_id, element_id, d=None):
    if await is_completed_today(session, user_id, d):
        return False
    session.add(DailyChallenge(
        user_id=user_id,
        date_str=today_str(d),
        element_id=element_id,
    ))
    await session.commit()
    return True


async def maybe_complete(session, user_id, opened_element_id):
    target = await pick_today_target(session)
    if target is None:
        return False, None
    if opened_element_id != target.id:
        return False, None
    await mark_completed(session, user_id, target.id)
    return True, target
