import logging
from datetime import datetime, timedelta

from sqlalchemy import and_, func, select

from database.models import (
    Achievement,
    Attempt,
    DailyChallenge,
    Element,
    User,
    UserAchievement,
    UserElement,
)

log = logging.getLogger(__name__)


async def _opened_count(session, user_id):
    q = select(func.count(UserElement.id)).where(UserElement.user_id == user_id)
    return (await session.execute(q)).scalar() or 0


async def check_first_steps(session, user_id):
    return (await _opened_count(session, user_id)) >= 10


async def check_alchemist(session, user_id):
    return (await _opened_count(session, user_id)) >= 50


async def check_master(session, user_id):
    return (await _opened_count(session, user_id)) >= 100


async def check_curious(session, user_id):
    user = await session.get(User, user_id)
    return user is not None and user.total_attempts >= 100


async def check_persistent(session, user_id):
    user = await session.get(User, user_id)
    return user is not None and user.failed_attempts >= 50


async def check_secret_finder(session, user_id):
    q = (
        select(Element)
        .join(UserElement, UserElement.element_id == Element.id)
        .where(and_(UserElement.user_id == user_id, Element.is_secret.is_(True)))
        .limit(1)
    )
    return (await session.execute(q)).scalar_one_or_none() is not None


async def check_philosopher(session, user_id):
    q = (
        select(UserElement)
        .join(Element, UserElement.element_id == Element.id)
        .where(and_(UserElement.user_id == user_id, Element.name == "жизнь"))
    )
    return (await session.execute(q)).scalar_one_or_none() is not None


_TIER1 = {"пар", "лава", "энергия", "болото", "облако", "пыль",
          "солнце", "море", "гора", "ветер"}


async def check_collector(session, user_id):
    q = (
        select(Element.name)
        .join(UserElement, UserElement.element_id == Element.id)
        .where(UserElement.user_id == user_id)
    )
    have = set((await session.execute(q)).scalars())
    return _TIER1.issubset(have)


async def check_lucky(session, user_id):
    q = (
        select(Attempt)
        .where(Attempt.user_id == user_id)
        .order_by(Attempt.id.desc())
        .limit(3)
    )
    last3 = (await session.execute(q)).scalars().all()
    if len(last3) < 3:
        return False
    return all(a.success and a.was_new for a in last3)


async def check_speedrun(session, user_id):
    cutoff = datetime.utcnow() - timedelta(hours=1)
    q = (
        select(func.count(UserElement.id))
        .where(and_(
            UserElement.user_id == user_id,
            UserElement.opened_at >= cutoff,
        ))
    )
    cnt = (await session.execute(q)).scalar() or 0
    return cnt >= 20


async def _daily_count(session, user_id):
    q = select(func.count(DailyChallenge.id)).where(DailyChallenge.user_id == user_id)
    return (await session.execute(q)).scalar() or 0


async def check_challenger(session, user_id):
    return (await _daily_count(session, user_id)) >= 1


async def check_daily_streak3(session, user_id):
    return (await _daily_count(session, user_id)) >= 3


CHECKERS = {
    "first_steps": check_first_steps,
    "alchemist": check_alchemist,
    "master": check_master,
    "curious": check_curious,
    "persistent": check_persistent,
    "secret_finder": check_secret_finder,
    "philosopher": check_philosopher,
    "collector": check_collector,
    "lucky": check_lucky,
    "speedrun": check_speedrun,
    "challenger": check_challenger,
    "daily_streak3": check_daily_streak3,
}


async def check_and_grant(session, user_id):
    got_codes = set()
    q = (
        select(Achievement.code)
        .join(UserAchievement, UserAchievement.achievement_id == Achievement.id)
        .where(UserAchievement.user_id == user_id)
    )
    for code in (await session.execute(q)).scalars():
        got_codes.add(code)

    all_ach = (await session.execute(select(Achievement))).scalars().all()
    catalog = {a.code: a for a in all_ach}

    new_ones = []
    for code, fn in CHECKERS.items():
        if code in got_codes:
            continue
        if code not in catalog:
            log.warning("В коде ачивка %s есть, а в БД её нет", code)
            continue
        try:
            ok = await fn(session, user_id)
        except Exception as exc:
            log.exception("Чекер %s упал: %s", code, exc)
            continue
        if ok:
            ach = catalog[code]
            session.add(UserAchievement(user_id=user_id, achievement_id=ach.id))
            new_ones.append(ach)

    if new_ones:
        await session.commit()

    return new_ones


async def list_user_achievements(session, user_id):
    q = (
        select(Achievement, UserAchievement.earned_at)
        .join(UserAchievement, UserAchievement.achievement_id == Achievement.id)
        .where(UserAchievement.user_id == user_id)
        .order_by(UserAchievement.earned_at)
    )
    return (await session.execute(q)).all()


async def list_all_achievements(session):
    return (await session.execute(
        select(Achievement).order_by(Achievement.id)
    )).scalars().all()
