from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dgm.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR


BG = RGBColor(0x14, 0x18, 0x2C)
FG = RGBColor(0xEC, 0xE2, 0xD0)
FIRE = RGBColor(0xFF, 0x6B, 0x35)
GOLD = RGBColor(0xF7, 0xB8, 0x01)
MINT = RGBColor(0x4E, 0xCD, 0xC4)
MUTED = RGBColor(0x8B, 0x90, 0xA8)
CARD = RGBColor(0x1F, 0x25, 0x42)
BORDER = RGBColor(0x2A, 0x32, 0x55)


def set_bg(slide, color=BG):
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0,
        Inches(13.333), Inches(7.5),
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()
    return bg


def add_text(slide, x, y, w, h, text, *,
             size=18, bold=False, color=FG,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
             font="Calibri"):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)
    tf.vertical_anchor = anchor

    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return box


def add_card(slide, x, y, w, h, fill=CARD, border=BORDER):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    shape.adjustments[0] = 0.08
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = border
    shape.line.width = Pt(1)
    return shape


def add_circle(slide, x, y, size, color=FIRE):
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, size, size)
    c.fill.solid()
    c.fill.fore_color.rgb = color
    c.line.fill.background()
    return c


def slide_title(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s)

    add_circle(s, Inches(1.0), Inches(0.6), Inches(0.4), FIRE)
    add_text(
        s, Inches(1.5), Inches(0.6), Inches(8), Inches(0.5),
        "ЗАЧЁТНЫЙ ПРОЕКТ - WebServer + API",
        size=14, bold=True, color=GOLD,
    )

    add_text(
        s, Inches(0.8), Inches(2.2), Inches(11.5), Inches(1.6),
        "Алхимик слов",
        size=72, bold=True, color=FG, font="Calibri",
    )

    add_text(
        s, Inches(0.8), Inches(3.6), Inches(11.5), Inches(0.8),
        "Telegram-бот: игра «соедини элементы»",
        size=24, color=MINT,
    )

    add_text(
        s, Inches(0.8), Inches(5.6), Inches(11.5), Inches(0.5),
        "Шумахов Дамир",
        size=20, bold=True, color=FG,
    )
    add_text(
        s, Inches(0.8), Inches(6.1), Inches(11.5), Inches(0.5),
        "Яндекс Лицей  -  2026",
        size=16, color=MUTED,
    )


def slide_idea(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s)

    add_text(
        s, Inches(0.8), Inches(0.6), Inches(11.5), Inches(0.6),
        "Идея проекта",
        size=36, bold=True, color=FIRE,
    )

    add_text(
        s, Inches(0.8), Inches(1.7), Inches(7), Inches(2.5),
        "Игра по мотивам Little Alchemy, "
        "перенесённая в Telegram. Игрок начинает с "
        "четырёх первоэлементов и смешивает их парами, "
        "открывая новые элементы.\n"
        "В игре есть отдельная ветка пасхалок про "
        "Яндекс Лицей: «лицей», «дедлайн», "
        "«кофе студента», «защита проекта».",
        size=18, color=FG,
    )

    add_card(s, Inches(8.4), Inches(1.6), Inches(4.1), Inches(1.6))
    add_text(
        s, Inches(8.4), Inches(1.7), Inches(4.1), Inches(0.6),
        "302",
        size=64, bold=True, color=FIRE, align=PP_ALIGN.CENTER,
    )
    add_text(
        s, Inches(8.4), Inches(2.7), Inches(4.1), Inches(0.4),
        "элементов в базе",
        size=14, color=MUTED, align=PP_ALIGN.CENTER,
    )

    add_card(s, Inches(8.4), Inches(3.4), Inches(4.1), Inches(1.6))
    add_text(
        s, Inches(8.4), Inches(3.5), Inches(4.1), Inches(0.6),
        "340+",
        size=64, bold=True, color=GOLD, align=PP_ALIGN.CENTER,
    )
    add_text(
        s, Inches(8.4), Inches(4.5), Inches(4.1), Inches(0.4),
        "рецептов комбинирования",
        size=14, color=MUTED, align=PP_ALIGN.CENTER,
    )

    add_card(s, Inches(0.8), Inches(5.2), Inches(11.7), Inches(1.4))
    add_text(
        s, Inches(1.1), Inches(5.3), Inches(11.1), Inches(0.5),
        "Решает задачу:",
        size=14, bold=True, color=MINT,
    )
    add_text(
        s, Inches(1.1), Inches(5.7), Inches(11.1), Inches(0.9),
        "сделать простую, но залипательную игру в Telegram "
        "с прогрессом, ачивками, ежедневным челленджем "
        "и общим рейтингом игроков.",
        size=15, color=FG,
    )


def slide_stack(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s)

    add_text(
        s, Inches(0.8), Inches(0.6), Inches(11.5), Inches(0.6),
        "Технологический стек",
        size=36, bold=True, color=FIRE,
    )

    rows = [
        ("aiogram 3", "Асинхронный фреймворк для Telegram-ботов", FIRE),
        ("SQLAlchemy 2 (async)", "ORM + асинхронные сессии", GOLD),
        ("aiosqlite", "Драйвер SQLite для async-режима", MINT),
        ("aiohttp", "HTTP-клиент к Wikipedia и Numbers API", FIRE),
        ("matplotlib", "Графики статистики и дерево рецептов", GOLD),
        ("pytest + pytest-asyncio", "Юнит-тесты на парсер и движок", MINT),
    ]

    y = 1.7
    for name, desc, color in rows:
        add_circle(s, Inches(0.9), Inches(y + 0.12), Inches(0.45), color)
        add_text(
            s, Inches(1.6), Inches(y), Inches(5), Inches(0.45),
            name, size=18, bold=True, color=FG,
        )
        add_text(
            s, Inches(1.6), Inches(y + 0.45), Inches(11), Inches(0.35),
            desc, size=14, color=MUTED,
        )
        y += 0.85


def slide_architecture(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s)

    add_text(
        s, Inches(0.8), Inches(0.6), Inches(11.5), Inches(0.6),
        "Архитектура: четыре слоя",
        size=36, bold=True, color=FIRE,
    )

    add_text(
        s, Inches(0.8), Inches(1.4), Inches(11.5), Inches(0.4),
        "Бизнес-логика отделена от Telegram - легко тестировать и расширять",
        size=14, color=MUTED,
    )

    blocks = [
        ("handlers/", "13 файлов",
         "Команды бота: /старт, /лаборатория, "
         "/статистика, /дерево, /лидерборд и т.д.",
         FIRE),
        ("services/", "7 модулей",
         "Игровая логика, ачивки, челлендж, "
         "графики, клиент API - без Telegram.",
         GOLD),
        ("database/", "models / db / seed",
         "8 ORM-моделей, async-движок, "
         "заливка JSON-данных при старте.",
         MINT),
        ("utils/ + data/", "парсер, JSON",
         "Разбор ввода, форматтеры, "
         "302 элемента и 340 рецептов в JSON.",
         FIRE),
    ]

    x_starts = [Inches(0.8), Inches(7.0)]
    y_starts = [Inches(2.2), Inches(4.7)]

    for i, (name, sub, desc, color) in enumerate(blocks):
        col = i % 2
        row = i // 2
        x = x_starts[col]
        y = y_starts[row]
        add_card(s, x, y, Inches(5.7), Inches(2.2))
        add_text(s, x + Inches(0.3), y + Inches(0.2),
                 Inches(5.1), Inches(0.5),
                 name, size=22, bold=True, color=color)
        add_text(s, x + Inches(0.3), y + Inches(0.75),
                 Inches(5.1), Inches(0.4),
                 sub, size=12, color=MUTED)
        add_text(s, x + Inches(0.3), y + Inches(1.2),
                 Inches(5.1), Inches(1),
                 desc, size=14, color=FG)


def slide_db(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s)

    add_text(
        s, Inches(0.8), Inches(0.6), Inches(11.5), Inches(0.6),
        "База данных - 8 таблиц через ORM",
        size=36, bold=True, color=FIRE,
    )

    tables = [
        ("User", "Игрок: telegram_id, имя, счётчики попыток"),
        ("Element", "Каталог элементов: название, эмодзи, уровень"),
        ("Recipe", "A + B = C, пары нормализованы по id"),
        ("UserElement", "Что юзер уже открыл"),
        ("Attempt", "Лог попыток - и удачных, и пустых"),
        ("Achievement", "Каталог 12 ачивок"),
        ("UserAchievement", "Кто какую ачивку получил"),
        ("DailyChallenge", "Выполнения челленджа по дням"),
    ]

    y = 1.7
    for i, (name, desc) in enumerate(tables):
        col = i % 2
        row = i // 2
        x = Inches(0.8 + col * 6.2)
        yy = Inches(1.7 + row * 1.05)
        add_card(s, x, yy, Inches(5.8), Inches(0.9))
        add_text(s, x + Inches(0.3), yy + Inches(0.12),
                 Inches(5.4), Inches(0.45),
                 name, size=18, bold=True, color=MINT)
        add_text(s, x + Inches(0.3), yy + Inches(0.5),
                 Inches(5.4), Inches(0.35),
                 desc, size=13, color=MUTED)


def slide_combine(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s)

    add_text(
        s, Inches(0.8), Inches(0.6), Inches(11.5), Inches(0.6),
        "Игровая механика - функция combine()",
        size=36, bold=True, color=FIRE,
    )

    add_text(
        s, Inches(0.8), Inches(1.4), Inches(11.5), Inches(0.4),
        "Сердце игры в services/game_engine.py",
        size=14, color=MUTED,
    )

    steps = [
        ("1", "Поиск", "Резолвим имена обоих элементов в БД (с учётом регистра и ё→е)"),
        ("2", "Проверка инвентаря", "Убеждаемся, что юзер открыл оба ингредиента"),
        ("3", "Нормализация", "Сортируем пару (a, b) по id - чтобы (вода, огонь) и (огонь, вода) были одно"),
        ("4", "Поиск рецепта", "SELECT по уникальному индексу (first_id, second_id)"),
        ("5", "Запись результата", "Если новый - в UserElement. Всегда - в Attempt для статистики"),
        ("6", "Возврат", "ComboResult со статусом: NEW / REPEAT / NO_RECIPE / MISSING / UNKNOWN"),
    ]

    y = 1.9
    for n, title, desc in steps:
        add_circle(s, Inches(0.9), Inches(y + 0.05), Inches(0.55), GOLD)
        add_text(s, Inches(0.9), Inches(y + 0.05),
                 Inches(0.55), Inches(0.55),
                 n, size=20, bold=True, color=BG,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(1.7), Inches(y), Inches(11), Inches(0.4),
                 title, size=16, bold=True, color=FG)
        add_text(s, Inches(1.7), Inches(y + 0.4), Inches(11), Inches(0.35),
                 desc, size=13, color=MUTED)
        y += 0.85


def slide_features(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s)

    add_text(
        s, Inches(0.8), Inches(0.6), Inches(11.5), Inches(0.6),
        "Возможности бота",
        size=36, bold=True, color=FIRE,
    )

    features = [
        ("🧪", "Лаборатория с FSM",
         "Машина состояний: выбор первого и второго элемента через "
         "inline-клавиатуру с пагинацией"),
        ("🌳", "Дерево рецептов",
         "Иерархический граф через matplotlib, неоткрытые элементы "
         "скрыты под '???'"),
        ("🎯", "Челлендж дня",
         "Случайный элемент-цель, одинаковый для всех в один день "
         "(детерминированный random.seed(date))"),
        ("🏆", "Лидерборд и ачивки",
         "Три рейтинга, 12 ачивок, личный профиль с любимым "
         "днём недели"),
        ("📚", "Энциклопедия",
         "Карточка элемента + краткое описание из Wikipedia API"),
        ("💬", "Inline-режим",
         "@алхимик_бот огонь в любом чате - бот предложит "
         "карточки элементов"),
    ]

    y_start = 1.5
    for i, (icon, name, desc) in enumerate(features):
        col = i % 2
        row = i // 2
        x = Inches(0.8 + col * 6.2)
        y = Inches(y_start + row * 1.85)

        add_card(s, x, y, Inches(5.8), Inches(1.65))
        add_text(s, x + Inches(0.3), y + Inches(0.15),
                 Inches(0.7), Inches(0.6),
                 icon, size=28, color=FG)
        add_text(s, x + Inches(1.0), y + Inches(0.2),
                 Inches(4.7), Inches(0.45),
                 name, size=16, bold=True, color=MINT)
        add_text(s, x + Inches(0.3), y + Inches(0.85),
                 Inches(5.3), Inches(0.75),
                 desc, size=12, color=MUTED)


def slide_conclusion(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s)

    add_text(
        s, Inches(0.8), Inches(0.6), Inches(11.5), Inches(0.6),
        "Итоги и что можно улучшить",
        size=36, bold=True, color=FIRE,
    )

    stats = [
        ("2700+", "строк Python кода", FIRE),
        ("8", "ORM-моделей", GOLD),
        ("13", "роутеров aiogram", MINT),
        ("20+", "юнит-тестов", FIRE),
    ]

    for i, (num, label, color) in enumerate(stats):
        x = Inches(0.8 + i * 3.1)
        add_card(s, x, Inches(1.6), Inches(2.9), Inches(1.6))
        add_text(s, x, Inches(1.7), Inches(2.9), Inches(0.7),
                 num, size=44, bold=True, color=color,
                 align=PP_ALIGN.CENTER)
        add_text(s, x, Inches(2.65), Inches(2.9), Inches(0.5),
                 label, size=13, color=MUTED, align=PP_ALIGN.CENTER)

    add_text(
        s, Inches(0.8), Inches(3.7), Inches(11.5), Inches(0.45),
        "Что можно доработать",
        size=20, bold=True, color=GOLD,
    )

    extensions = [
        "Перевести SQLite на PostgreSQL для постоянного хранения на хостинге",
        "Добавить реферальную систему через deep-link приглашения",
        "Сделать многопользовательский режим: совместное открытие, обмен элементами",
        "Расширить базу до 500+ элементов и добавить категории",
    ]

    y = 4.3
    for line in extensions:
        add_circle(s, Inches(0.9), Inches(y + 0.12), Inches(0.18), MINT)
        add_text(s, Inches(1.3), Inches(y), Inches(11), Inches(0.45),
                 line, size=15, color=FG)
        y += 0.55

    add_text(
        s, Inches(0.8), Inches(6.8), Inches(11.5), Inches(0.5),
        "Спасибо за внимание",
        size=20, bold=True, color=FG, align=PP_ALIGN.CENTER,
    )


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slide_title(prs)
    slide_idea(prs)
    slide_stack(prs)
    slide_architecture(prs)
    slide_db(prs)
    slide_combine(prs)
    slide_features(prs)
    slide_conclusion(prs)

    out = "Презентация_Алхимик_слов.pptx"
    prs.save(out)
    print(f"Готово: {out}")


if __name__ == "__main__":
    main()
