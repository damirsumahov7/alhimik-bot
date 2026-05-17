import html
import random

from services.game_engine import ComboStatus


_FAIL = [
    "Тишина... ничего не получилось.",
    "Эта пара не работает. Алхимия требует другого подхода.",
    "Нет, так не выйдет. Попробуй другое сочетание.",
    "Эти двое отказываются дружить.",
    "Из такой смеси ничего не выходит. Подумай ещё.",
]

_NEW = [
    "✨ Новый элемент!",
    "🎉 Открытие!",
    "🌟 Что-то получилось!",
    "🔮 Это что-то новенькое!",
]

_REPEAT = [
    "Этот элемент у тебя уже есть.",
    "Уже открыт. Дальше!",
    "Это знакомое. Двигайся дальше.",
]


def esc(s):
    return html.escape(s, quote=False)


def format_combo_result(res):
    st = res.status

    if st == ComboStatus.NEW:
        line1 = random.choice(_NEW)
        desc = res.result.description or ""
        return (
            f"{line1}\n\n"
            f"{esc(res.a.emoji)} <b>{esc(res.a.title)}</b> + "
            f"{esc(res.b.emoji)} <b>{esc(res.b.title)}</b>\n"
            f"= {esc(res.result.emoji)} <b>{esc(res.result.title)}</b>\n\n"
            f"<i>{esc(desc)}</i>"
        )

    if st == ComboStatus.REPEAT:
        line = random.choice(_REPEAT)
        return (
            f"{line}\n"
            f"{esc(res.a.emoji)} {esc(res.a.title)} + "
            f"{esc(res.b.emoji)} {esc(res.b.title)} "
            f"= {esc(res.result.emoji)} {esc(res.result.title)}"
        )

    if st == ComboStatus.NO_RECIPE:
        return random.choice(_FAIL)

    if st == ComboStatus.MISSING:
        return (
            f"Сначала нужно открыть «{esc(res.missing_name)}». "
            "Глянь в /мои чтобы посмотреть инвентарь."
        )

    if st == ComboStatus.UNKNOWN:
        return (
            f"Не знаю такого слова: «{esc(res.missing_name or '')}». "
            "Точно правильно написал? Можно ввести /мои и скопировать оттуда."
        )

    return "Что-то пошло не так."


def format_inventory_page(elements, page, per_page=20):
    if not elements:
        return ("Пока ничего не открыто. Начни с базовых: огонь, вода, земля, воздух.", 1)

    total = len(elements)
    pages = (total + per_page - 1) // per_page
    page = max(0, min(page, pages - 1))
    chunk = elements[page * per_page: page * per_page + per_page]

    lines = [f"<b>📦 Инвентарь</b> - {total} элементов (стр. {page + 1}/{pages})", ""]
    for e in chunk:
        secret = " 🗝" if e.is_secret else ""
        lines.append(f"{e.emoji} {esc(e.title)}{secret}")
    return "\n".join(lines), pages


def format_achievements(granted, all_ach):
    got = {a.code: ts for a, ts in granted}

    lines = ["<b>🏆 Достижения</b>", ""]
    for a in all_ach:
        if a.code in got:
            when = got[a.code]
            lines.append(
                f"{a.emoji} <b>{esc(a.title)}</b> - получено "
                f"<i>{when.strftime('%d.%m.%Y')}</i>\n"
                f"   <i>{esc(a.description)}</i>"
            )
        else:
            lines.append(
                f"🔒 <s>{esc(a.title)}</s>\n"
                f"   <i>{esc(a.description)}</i>"
            )
    return "\n".join(lines)


def format_new_achievement(ach):
    return (
        f"\n🎖 <b>Новое достижение!</b>\n"
        f"{ach.emoji} <b>{esc(ach.title)}</b> - <i>{esc(ach.description)}</i>"
    )


def format_progress_bar(opened, total, width=16):
    if total <= 0:
        return ""
    ratio = opened / total
    if ratio < 0:
        ratio = 0
    if ratio > 1:
        ratio = 1
    filled = round(width * ratio)
    return "▰" * filled + "▱" * (width - filled)
