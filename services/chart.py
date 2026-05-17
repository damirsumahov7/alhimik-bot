import io
import logging
from collections import Counter
from datetime import datetime, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sqlalchemy import and_, select

from database.models import Element, UserElement

log = logging.getLogger(__name__)


def _to_png(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf


async def build_openings_by_day(session, user_id, days=14):
    since = datetime.utcnow() - timedelta(days=days)
    q = (
        select(UserElement.opened_at)
        .where(and_(UserElement.user_id == user_id, UserElement.opened_at >= since))
    )
    times = (await session.execute(q)).scalars().all()

    by_day = Counter()
    for t in times:
        by_day[t.strftime("%d.%m")] += 1

    labels = []
    values = []
    for i in range(days, 0, -1):
        d = (datetime.utcnow() - timedelta(days=i - 1)).strftime("%d.%m")
        labels.append(d)
        values.append(by_day.get(d, 0))

    fig, ax = plt.subplots(figsize=(9, 4))
    bars = ax.bar(labels, values, color="#7E57C2", edgecolor="#4527A0")
    ax.set_title(f"Открытия за последние {days} дней", fontsize=13)
    ax.set_ylabel("элементов")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="x", rotation=45)

    for b, v in zip(bars, values):
        if v > 0:
            ax.text(
                b.get_x() + b.get_width() / 2,
                v + 0.05,
                str(v),
                ha="center", va="bottom", fontsize=8,
            )

    fig.tight_layout()
    return _to_png(fig)


async def build_tier_pie(session, user_id):
    q = (
        select(Element.tier)
        .join(UserElement, UserElement.element_id == Element.id)
        .where(UserElement.user_id == user_id)
    )
    tiers = list((await session.execute(q)).scalars())
    if not tiers:
        fig, ax = plt.subplots(figsize=(5, 5))
        ax.text(0.5, 0.5, "Пока ничего не открыто", ha="center", va="center")
        ax.axis("off")
        return _to_png(fig)

    cnt = Counter(tiers)
    labels = []
    values = []
    for tier in sorted(cnt.keys()):
        labels.append(f"Уровень {tier}")
        values.append(cnt[tier])

    palette = [
        "#FF7043", "#FFB300", "#FDD835", "#7CB342", "#26A69A",
        "#29B6F6", "#5C6BC0", "#7E57C2", "#AB47BC", "#EC407A",
        "#8D6E63", "#78909C", "#BDBDBD",
    ]
    colors = [palette[i % len(palette)] for i in range(len(values))]

    fig, ax = plt.subplots(figsize=(6, 6))
    _, _, autotexts = ax.pie(
        values,
        labels=labels,
        autopct="%1.0f%%",
        colors=colors,
        startangle=90,
        wedgeprops={"edgecolor": "white", "linewidth": 1.5},
    )
    for t in autotexts:
        t.set_color("white")
        t.set_fontsize(9)
    ax.set_title("Открытия по уровням сложности", fontsize=13)
    return _to_png(fig)


def build_simple_text_chart(label_values):
    if not label_values:
        return "(пусто)"
    top = max(v for _, v in label_values) or 1
    out = []
    for label, v in label_values:
        bar_len = round(20 * v / top)
        bar = "█" * bar_len
        out.append(f"{label:>8} | {bar} {v}")
    return "\n".join(out)
