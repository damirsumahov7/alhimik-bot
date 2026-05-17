import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from database.models import Base, Element, Recipe, User, UserElement


@pytest_asyncio.fixture
async def session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with SessionLocal() as s:
        fire = Element(name="огонь", title="Огонь", emoji="🔥", is_basic=True, tier=0)
        water = Element(name="вода", title="Вода", emoji="💧", is_basic=True, tier=0)
        earth = Element(name="земля", title="Земля", emoji="🌍", is_basic=True, tier=0)
        air = Element(name="воздух", title="Воздух", emoji="💨", is_basic=True, tier=0)
        steam = Element(name="пар", title="Пар", emoji="♨️", tier=1)
        lava = Element(name="лава", title="Лава", emoji="🌋", tier=1)
        s.add_all([fire, water, earth, air, steam, lava])
        await s.commit()
        for e in (fire, water, earth, air, steam, lava):
            await s.refresh(e)

        a, b = sorted([fire.id, water.id])
        s.add(Recipe(first_id=a, second_id=b, result_id=steam.id))
        a, b = sorted([fire.id, earth.id])
        s.add(Recipe(first_id=a, second_id=b, result_id=lava.id))

        u = User(id=42, username="tester", first_name="Тестер")
        s.add(u)
        await s.commit()
        for e in (fire, water, earth, air):
            s.add(UserElement(user_id=u.id, element_id=e.id))
        await s.commit()

        yield s

    await engine.dispose()
