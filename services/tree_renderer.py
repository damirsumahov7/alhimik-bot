import io
import logging

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sqlalchemy import select

from database.models import Element, Recipe, UserElement

log = logging.getLogger(__name__)

MAX_DEPTH = 5
MAX_NODES = 50


async def _opened_ids(session, user_id):
    if user_id is None:
        return set()
    q = select(UserElement.element_id).where(UserElement.user_id == user_id)
    return set((await session.execute(q)).scalars())


async def _collect_tree(session, root_id):
    levels = {}
    parents = {}
    cache = {}

    queue = [(root_id, 0)]
    visited = set()

    while queue and len(visited) < MAX_NODES:
        cur_id, depth = queue.pop(0)
        if cur_id in visited:
            continue
        visited.add(cur_id)

        cur_el = await session.get(Element, cur_id)
        if cur_el is None:
            continue
        cache[cur_id] = cur_el
        if depth not in levels:
            levels[depth] = []
        levels[depth].append(cur_id)

        if depth >= MAX_DEPTH:
            continue

        rec = (await session.execute(
            select(Recipe).where(Recipe.result_id == cur_id).limit(1)
        )).scalar_one_or_none()
        if rec is None:
            continue

        parents[cur_id] = (rec.first_id, rec.second_id)
        if rec.first_id not in visited:
            queue.append((rec.first_id, depth + 1))
        if rec.second_id not in visited:
            queue.append((rec.second_id, depth + 1))

    return levels, parents, cache


async def build_recipe_tree(session, element_id, user_id=None):
    levels, parents, cache = await _collect_tree(session, element_id)
    if not levels:
        return None

    opened = await _opened_ids(session, user_id)

    positions = {}
    max_depth = max(levels.keys())
    for d, ids in levels.items():
        n = len(ids)
        for i, nid in enumerate(ids):
            x = (i + 1) / (n + 1)
            y = (max_depth - d) / max(max_depth, 1)
            positions[nid] = (x, y)

    fig, ax = plt.subplots(figsize=(12, max(5, max_depth * 1.6)))

    for child_id, (p1, p2) in parents.items():
        if child_id not in positions:
            continue
        x_c, y_c = positions[child_id]
        for p_id in (p1, p2):
            if p_id not in positions:
                continue
            x_p, y_p = positions[p_id]
            ax.plot(
                [x_p, x_c], [y_p, y_c],
                color="#888", linewidth=1.5, zorder=1,
            )

    for nid, (x, y) in positions.items():
        el = cache.get(nid)
        if el is None:
            continue
        is_target = (nid == element_id)
        is_open = (nid in opened) or (user_id is None)

        if is_target:
            face = "#FF7043"
            edge = "#BF360C"
            label = f"{el.emoji} {el.title}"
        elif is_open:
            face = "#A5D6A7"
            edge = "#2E7D32"
            label = f"{el.emoji} {el.title}"
        else:
            face = "#E0E0E0"
            edge = "#9E9E9E"
            label = "???"

        ax.scatter(
            [x], [y], s=2400, c=face, edgecolors=edge,
            linewidths=2, zorder=2,
        )
        ax.text(
            x, y, label,
            ha="center", va="center", fontsize=9, zorder=3,
        )

    target_label = cache.get(element_id).title if element_id in cache else "?"
    ax.set_title(f"Дерево рецептов: {target_label}", fontsize=14)
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.1, 1.15)
    ax.set_axis_off()

    legend_lines = [
        ("Целевой", "#FF7043"),
        ("Уже открыт", "#A5D6A7"),
        ("Ещё не открыт", "#E0E0E0"),
    ]
    for i, (text, color) in enumerate(legend_lines):
        ax.scatter([0.02], [-0.04 - i * 0.04], s=160, c=color,
                   edgecolors="#555", linewidths=1, transform=ax.transAxes,
                   clip_on=False)
        ax.text(0.05, -0.04 - i * 0.04, text, fontsize=9,
                transform=ax.transAxes, va="center")

    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf
