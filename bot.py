import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand, ErrorEvent

from config import settings
from database.db import init_db
from database.seed import seed_all
from services.api_client import close_session

from handlers import start as h_start
from handlers import game as h_game
from handlers import stats as h_stats
from handlers import hint as h_hint
from handlers import achievements as h_ach
from handlers import leaderboard as h_lb
from handlers import history as h_history
from handlers import encyclopedia as h_wiki
from handlers import search as h_search
from handlers import challenge as h_challenge
from handlers import tree as h_tree
from handlers import inline as h_inline
from handlers import profile as h_profile


async def main():
    logging.basicConfig(
        level=settings.log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stdout,
    )
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    log = logging.getLogger("bot")

    if not settings.bot_token:
        log.error("Нет BOT_TOKEN. Создай .env (см. .env.example).")
        sys.exit(1)

    await init_db()
    await seed_all()
    log.info("База готова, элементы и рецепты залиты")

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    await bot.set_my_commands([
        BotCommand(command="start", description="Запуск"),
        BotCommand(command="help", description="Как играть"),
        BotCommand(command="lab", description="Лаборатория"),
        BotCommand(command="hint", description="Подсказка"),
        BotCommand(command="stats", description="Статистика и графики"),
        BotCommand(command="ach", description="Достижения"),
        BotCommand(command="daily", description="Челлендж дня"),
        BotCommand(command="top", description="Лидерборд"),
        BotCommand(command="history", description="Последние попытки"),
        BotCommand(command="wiki", description="Энциклопедия элемента"),
        BotCommand(command="search", description="Найти комбинации с элементом"),
        BotCommand(command="tree", description="Дерево рецептов"),
        BotCommand(command="profile", description="Мой профиль"),
        BotCommand(command="reset", description="Сбросить прогресс"),
    ])

    dp.include_router(h_start.router)
    dp.include_router(h_stats.router)
    dp.include_router(h_hint.router)
    dp.include_router(h_ach.router)
    dp.include_router(h_lb.router)
    dp.include_router(h_history.router)
    dp.include_router(h_wiki.router)
    dp.include_router(h_search.router)
    dp.include_router(h_challenge.router)
    dp.include_router(h_tree.router)
    dp.include_router(h_profile.router)
    dp.include_router(h_inline.router)
    dp.include_router(h_game.router)

    @dp.errors()
    async def on_error(event: ErrorEvent):
        log.exception("Что-то упало: %s", event.exception)
        msg = getattr(event.update, "message", None)
        if msg is not None:
            try:
                await msg.answer(
                    "Упс, у меня внутри что-то сломалось. "
                    "Попробуй ещё раз, если будет повторяться - /start."
                )
            except Exception:
                pass

    log.info("Поехали")
    try:
        await dp.start_polling(bot)
    finally:
        await close_session()
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
