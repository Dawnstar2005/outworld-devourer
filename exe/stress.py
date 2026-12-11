"""Release-ийн өмнөх QA: dungeon-ий тулаануудыг App-аар (жинхэнэ дэлгэцийн урсгал) дараалан
тоглуулж, тоглоом унахгүй байгааг шалгана — 12/6-ны «50 тулаан дараалан алдаагүй» шаардлага.

    python -m exe.stress                 # 50 тулаан, суусан ai/-тай (байхгүй бол түр босс)
    python -m exe.stress --battles 10 --placeholder

Баатруудыг bots/-ийн bot-ууд ээлжлэн тоглоно. Ялбал дараагийн үе, ялагдвал тухайн үеийг
дахин; бүх үеийг давбал 1-1-ээс эхэлнэ. Дэлгэц бүрийг (тулаан, шагнал, газрын зураг) зурж,
олзыг хуваарилна. Ахиц, тохиргоо, log нь түр хавтсанд — тоглогчийн файлд хүрэхгүй.
"""

from __future__ import annotations

import argparse
import os
import random
import sys
import tempfile
import time
import traceback
from dataclasses import dataclass, field

MAX_FRAMES_PER_BATTLE = 20000


@dataclass
class StressResult:
    battles: int = 0
    errors: int = 0
    wins: int = 0
    final_played: int = 0
    furthest: str = "1-1"
    level: int = 1
    logs: int = 0
    seconds: float = 0.0
    sequence: list = field(default_factory=list)      # ["1-1W", "1-2L", ...]
    tracebacks: list = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.errors == 0 and self.battles > 0


def run_stress(battles: int = 50, placeholder: bool = False, seed: int = 0,
               draw_every: int = 15) -> StressResult:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    import pygame

    from bots import HERO_BOTS
    from engine import HEROES
    from engine.dungeon import HERO_UIDS
    from game.app import App
    from game.boss_driver import PlaceholderBoss, make_boss
    from game.campaign import FINAL_STAGE, STAGE_KEYS, Campaign
    from game.session import GameSession
    from game.settings import Settings
    from learning import GameLogger

    res = StressResult()
    names = [n for n in HERO_BOTS if n != "random"]
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        camp = Campaign.load(os.path.join(tmp, "save.json"), rng=random.Random(seed))
        logger = GameLogger(os.path.join(tmp, "logs"), human_side=HEROES)
        app = App(GameSession(human_side=HEROES), boss_step_delay=0.0, start_screen="menu",
                  sound=False, campaign=camp, settings=Settings(), logger=logger,
                  boss=PlaceholderBoss(seed=seed) if placeholder else None,
                  boss_factory=lambda mode: make_boss(mode=mode, seed=seed))
        key = "1-1"
        for n in range(battles):
            bot = HERO_BOTS[names[n % len(names)]](seed=seed + n)
            try:
                app.start_stage(key)
                frames = 0
                while app.screen_name == "game" and frames < MAX_FRAMES_PER_BATTLE:
                    if app.session.human_to_act and not app.anim.busy and not app.paused:
                        app.play(bot.choose(app.state))
                    app.update(0.1)
                    if frames % draw_every == 0:
                        app.draw()
                    frames += 1
                    if not app.session.human_to_act:
                        time.sleep(0.001)          # боссын thread-д цаг өгнө
                if app.screen_name != "reward":
                    raise RuntimeError(f"{key}: {frames} кадрын дараа дэлгэц {app.screen_name}")
                r = app.reward
                app.draw()
                if r.drop and r.assigned_to is None:
                    hero = min(HERO_UIDS, key=lambda u: len(camp.items(u)))
                    app._assign_drop(hero if camp.can_equip(hero) else "bag")
                app.draw()
                res.battles += 1
                res.wins += r.won
                res.final_played += key == FINAL_STAGE
                res.sequence.append(f"{key}{'W' if r.won else 'L'}")
                if STAGE_KEYS.index(key) > STAGE_KEYS.index(res.furthest):
                    res.furthest = key
                if r.won:
                    key = r.unlocked or STAGE_KEYS[(STAGE_KEYS.index(key) + 1) % len(STAGE_KEYS)]
                app.go_map(key)
                app.draw()
            except Exception:
                res.errors += 1
                res.tracebacks.append(traceback.format_exc())
                app.go_map("1-1")
        res.level = camp.level
        logger.close("quit")
        res.logs = len([f for f in os.listdir(os.path.join(tmp, "logs")) if f.endswith(".jsonl")])
        pygame.quit()
    res.seconds = time.perf_counter() - t0
    return res


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m exe.stress", description=__doc__.splitlines()[0])
    p.add_argument("--battles", type=int, default=50)
    p.add_argument("--placeholder", action="store_true", help="ai/-ийн оронд түр босс")
    p.add_argument("--seed", type=int, default=0)
    args = p.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    r = run_stress(args.battles, args.placeholder, args.seed)
    for tb in r.tracebacks:
        print(tb, file=sys.stderr)
    print(f"{r.battles} тулаан, алдаа {r.errors}, {r.seconds:.0f} сек")
    print(f"ялалт {r.wins}/{r.battles}, хамгийн хол үе {r.furthest}, level {r.level}, "
          f"5-4 тоглосон {r.final_played}, log {r.logs}")
    print(" ".join(r.sequence))
    return 0 if r.ok else 1


if __name__ == "__main__":
    sys.exit(main())
