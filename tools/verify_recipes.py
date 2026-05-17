import json
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load(name):
    with open(DATA / name, encoding="utf-8") as f:
        return json.load(f)


def main():
    elements = load("elements.json")
    recipes = load("recipes.json")

    names = {e["name"]: e for e in elements}
    problems = []

    for r in recipes:
        for key in ("a", "b", "result"):
            if r[key] not in names:
                problems.append(
                    f"Рецепт {r['a']}+{r['b']}={r['result']}: "
                    f"элемент «{r[key]}» отсутствует в elements.json"
                )

    pair_to_result = {}
    for r in recipes:
        a, b = sorted([r["a"], r["b"]])
        key = (a, b)
        if key in pair_to_result and pair_to_result[key] != r["result"]:
            problems.append(
                f"Пара ({a}, {b}) даёт два разных результата: "
                f"{pair_to_result[key]} и {r['result']}"
            )
        pair_to_result[key] = r["result"]

    basics = [e["name"] for e in elements if e.get("is_basic")]
    expected_basics = {"огонь", "вода", "земля", "воздух"}
    if set(basics) != expected_basics:
        problems.append(
            f"Базовые элементы должны быть {expected_basics}, а у нас {set(basics)}"
        )

    open_set = set(basics)
    queue = deque([(e["name"], e["name"]) for e in elements if e.get("is_basic")])
    changed = True
    while changed:
        changed = False
        for r in recipes:
            if r["a"] in open_set and r["b"] in open_set and r["result"] not in open_set:
                open_set.add(r["result"])
                changed = True

    unreachable = [e["name"] for e in elements if e["name"] not in open_set]
    if unreachable:
        problems.append(
            "Недостижимые элементы (нет цепочки от базовых): "
            + ", ".join(unreachable)
        )

    print(f"Элементов: {len(elements)}")
    print(f"Рецептов: {len(recipes)}")
    print(f"Уникальных пар: {len(pair_to_result)}")
    print(f"Достижимо элементов: {len(open_set)} / {len(elements)}")

    if problems:
        print("\nПроблемы:")
        for p in problems:
            print(f"  - {p}")
        return 1

    print("\nВсё чисто.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
