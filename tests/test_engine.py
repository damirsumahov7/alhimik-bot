import pytest

from services.game_engine import ComboStatus, combine, find_element


pytestmark = pytest.mark.asyncio


async def test_find_element_by_name(session):
    el = await find_element(session, "огонь")
    assert el is not None
    assert el.name == "огонь"


async def test_find_element_case_insensitive(session):
    el = await find_element(session, "  ОгОнЬ  ")
    assert el is not None
    assert el.name == "огонь"


async def test_find_element_unknown(session):
    el = await find_element(session, "нечто_странное")
    assert el is None


async def test_combine_new(session):
    res = await combine(session, user_id=42, name_a="огонь", name_b="вода")
    assert res.status == ComboStatus.NEW
    assert res.result is not None
    assert res.result.name == "пар"


async def test_combine_repeat(session):
    res1 = await combine(session, 42, "огонь", "вода")
    assert res1.status == ComboStatus.NEW
    res2 = await combine(session, 42, "огонь", "вода")
    assert res2.status == ComboStatus.REPEAT


async def test_combine_no_recipe(session):
    res = await combine(session, 42, "огонь", "воздух")
    assert res.status == ComboStatus.NO_RECIPE


async def test_combine_unknown(session):
    res = await combine(session, 42, "огонь", "что-то_странное")
    assert res.status == ComboStatus.UNKNOWN


async def test_combine_missing_ingredient(session):
    res = await combine(session, 42, "пар", "воздух")
    assert res.status == ComboStatus.MISSING


async def test_combine_symmetric(session):
    res1 = await combine(session, 42, "огонь", "вода")
    assert res1.status == ComboStatus.NEW
    res2 = await combine(session, 42, "вода", "огонь")
    assert res2.status == ComboStatus.REPEAT
    assert res2.result.name == "пар"


async def test_total_attempts_increments(session):
    from database.models import User
    await combine(session, 42, "огонь", "вода")
    await combine(session, 42, "огонь", "воздух")
    user = await session.get(User, 42)
    assert user.total_attempts == 2
    assert user.failed_attempts == 1
