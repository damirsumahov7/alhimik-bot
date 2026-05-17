import asyncio
import logging
import random

import aiohttp

log = logging.getLogger(__name__)

WIKI_URL = "https://ru.wikipedia.org/api/rest_v1/page/summary/{title}"
NUMBERS_URL = "http://numbersapi.com/{n}/trivia"

_wiki_cache = {}
_numbers_cache = {}

_TIMEOUT = aiohttp.ClientTimeout(total=6)

_session = None
_session_lock = asyncio.Lock()


async def _get_session():
    global _session
    async with _session_lock:
        if _session is None or _session.closed:
            _session = aiohttp.ClientSession(timeout=_TIMEOUT)
        return _session


async def close_session():
    global _session
    if _session is not None and not _session.closed:
        await _session.close()
        _session = None


async def wiki_summary(title):
    key = title.strip().lower()
    if key in _wiki_cache:
        return _wiki_cache[key]

    url = WIKI_URL.format(title=key)
    try:
        s = await _get_session()
        async with s.get(url) as resp:
            if resp.status != 200:
                _wiki_cache[key] = None
                return None
            data = await resp.json()
            extract = data.get("extract")
            if not extract:
                _wiki_cache[key] = None
                return None
            if len(extract) > 350:
                extract = extract[:350].rsplit(" ", 1)[0] + "..."
            _wiki_cache[key] = extract
            return extract
    except (aiohttp.ClientError, asyncio.TimeoutError) as e:
        log.warning("Wikipedia не ответила для %r: %s", title, e)
        return None


async def number_trivia(n):
    if n in _numbers_cache:
        return _numbers_cache[n]
    url = NUMBERS_URL.format(n=n)
    try:
        s = await _get_session()
        async with s.get(url) as resp:
            if resp.status != 200:
                _numbers_cache[n] = None
                return None
            text = (await resp.text()).strip()
            _numbers_cache[n] = text
            return text
    except (aiohttp.ClientError, asyncio.TimeoutError) as e:
        log.warning("Numbers API не ответил для %d: %s", n, e)
        return None


async def hint_for_unknown(titles):
    cand = list(titles)
    random.shuffle(cand)
    for t in cand[:5]:
        h = await wiki_summary(t)
        if h:
            return t, h
    return None
