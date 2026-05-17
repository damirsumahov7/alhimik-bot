import html
import logging
import uuid

from aiogram import Router
from aiogram.types import (
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
)
from sqlalchemy import or_, select

from database.db import get_session
from database.models import Element

router = Router(name="inline")
log = logging.getLogger(__name__)

MAX_RESULTS = 20


def _esc(s):
    return html.escape(s or "", quote=False)


@router.inline_query()
async def inline_search(q: InlineQuery):
    text = (q.query or "").strip().lower()
    text = text.replace("ё", "е")

    async with get_session() as session:
        if not text:
            stmt = (
                select(Element)
                .where(Element.is_secret.is_(False))
                .order_by(Element.tier, Element.name)
                .limit(MAX_RESULTS)
            )
        else:
            stmt = (
                select(Element)
                .where(or_(
                    Element.name.ilike(f"%{text}%"),
                    Element.title.ilike(f"%{text}%"),
                ))
                .where(Element.is_secret.is_(False))
                .limit(MAX_RESULTS)
            )
        elements = (await session.execute(stmt)).scalars().all()

    results = []
    for el in elements:
        descr = el.description or "-"
        msg = (
            f"{el.emoji} <b>{_esc(el.title)}</b>\n"
            f"<i>{_esc(descr)}</i>"
        )
        results.append(InlineQueryResultArticle(
            id=str(uuid.uuid4()),
            title=f"{el.emoji} {el.title}",
            description=descr[:80],
            input_message_content=InputTextMessageContent(
                message_text=msg,
                parse_mode="HTML",
            ),
        ))

    await q.answer(results, cache_time=10, is_personal=False)
