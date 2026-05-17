from sqlalchemy import desc, func, select

from database.models import User, UserElement


async def top_by_openings(session, limit=10):
    q = (
        select(
            User.id,
            User.username,
            User.first_name,
            func.count(UserElement.id).label("opened"),
        )
        .join(UserElement, UserElement.user_id == User.id, isouter=True)
        .group_by(User.id)
        .order_by(desc("opened"))
        .limit(limit)
    )
    return (await session.execute(q)).all()


async def top_by_attempts(session, limit=10):
    q = (
        select(User.id, User.username, User.first_name, User.total_attempts)
        .where(User.total_attempts > 0)
        .order_by(desc(User.total_attempts))
        .limit(limit)
    )
    return (await session.execute(q)).all()


async def top_by_accuracy(session, limit=10, min_attempts=30):
    users = (await session.execute(
        select(User).where(User.total_attempts >= min_attempts)
    )).scalars().all()

    rows = []
    for u in users:
        success = u.total_attempts - u.failed_attempts
        accuracy = success / u.total_attempts
        rows.append((u.id, u.username, u.first_name, accuracy, u.total_attempts))

    rows.sort(key=lambda r: r[3], reverse=True)
    return rows[:limit]
