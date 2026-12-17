"""Суралцахын дээд хязгаар: босс тоглогч бүрд стратегиа тохируулбал хэр их ашиг гарах вэ.

    python -m experiments.strategy_bound [--search 40] [--validate 200]

Bot бүрийн эсрэг 36 стратеги (6 онилох эрэмбэ × 6 үнэлгээний жин)-ийг ЖИНХЭНЭ bot дээр нь хайна —
бодит суралцалтаас илүү давуу нөхцөл. Дараа нь шинэ seed-ээр гурвыг харьцуулна:
  тоглогч бүрийн хамгийн сайн  |  бүх тоглогчид нэг ерөнхий хамгийн сайн  |  default.
Тоглогч бүрийнх нь ерөнхийгөөс илүү гарахгүй бол энэ хөшүүргээр «суралцах» ашиггүй гэсэн үг.
"""

from __future__ import annotations

import argparse
import itertools
import multiprocessing as mp
import sys

BOTS = ("greedy", "healer_reliant", "mage_reliant", "aggressive", "cautious")
PRIORITIES = {"equal": (1, 1, 1), "back": (.5, 1.5, 1.5), "mage": (.8, 1.8, .8),
              "healer": (.8, 1, 1.8), "knight": (1.8, .8, .8), "ignore_healer": (1.2, 1.2, .5)}
WEIGHTS = {"default": {}, "safe": {"boss_hp": 4.0, "boss_safety": .6},
           "aggressive": {"hero_damage": 4.5, "hero_dead": 4.0}, "kill": {"hero_dead": 5.0},
           "kite": {"boss_safety": 1.0}, "curse": {"curse": 1.0}}
DEFAULT = ("equal", "default")


def _battle(job) -> tuple:
    from ai import BossAI
    from ai.evaluate import DEFAULT_WEIGHTS
    from bots import HERO_BOTS, play_match
    bot, pr, wt, seed = job
    boss = BossAI(profile={"target_priority": dict(zip(("knight", "mage", "healer"), PRIORITIES[pr]))},
                  weights=dict(DEFAULT_WEIGHTS, **WEIGHTS[wt]), seed=seed)
    return (bot, pr, wt), play_match(HERO_BOTS[bot](seed=seed), boss).winner == "demons"


def win_rates(pool, configs, seeds) -> dict:
    out: dict = {}
    for key, win in pool.imap_unordered(_battle, [(*c, s) for c in configs for s in seeds], 8):
        out.setdefault(key, []).append(win)
    return {k: sum(v) / len(v) for k, v in out.items()}


def pick(rates: dict, combos: list) -> tuple:
    """(bot бүрийн хамгийн сайн, ерөнхий хамгийн сайн) — хайлтын дүнгээс."""
    per_bot = {b: max(combos, key=lambda c: rates[(b, *c)]) for b in BOTS}
    generic = max(combos, key=lambda c: sum(rates[(b, *c)] for b in BOTS))
    return per_bot, generic


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m experiments.strategy_bound")
    p.add_argument("--search", type=int, default=40, help="хайлтын seed (bot × стратеги бүрт)")
    p.add_argument("--validate", type=int, default=200, help="шалгалтын шинэ seed")
    args = p.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    combos = list(itertools.product(PRIORITIES, WEIGHTS))
    with mp.Pool(max(1, mp.cpu_count() - 2)) as pool:
        rates = win_rates(pool, [(b, *c) for b in BOTS for c in combos],
                          range(20000, 20000 + args.search))
        per_bot, generic = pick(rates, combos)
        configs = {(b, *c) for b in BOTS for c in (per_bot[b], generic, DEFAULT)}
        val = win_rates(pool, sorted(configs), range(50000, 50000 + args.validate))
    print(f"ерөнхий хамгийн сайн: {generic}")
    print("bot | өөрийнх нь хамгийн сайн | тусгай | ерөнхий | default (боссын ялалт, шинэ seed)")
    rows = [[val[(b, *c)] for c in (per_bot[b], generic, DEFAULT)] for b in BOTS]
    for b, r in zip(BOTS, rows):
        print(f"{b} | {per_bot[b]} | " + " | ".join(f"{x:.1%}" for x in r))
    print("дундаж | | " + " | ".join(f"{sum(c) / len(c):.1%}" for c in zip(*rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
