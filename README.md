# Outworld Devourer

AI босстой, 2D ээлжит тактик тоглоом. Knight, Mage, Healer гурав Demon Lord + 2 Imp-тэй 8×8 талбар дээр тулалдана.
Босс хэн рүү, ямар ур чадвар хэрэглэхээ тоглогчийн хариуг тооцоолж өөрөө шийднэ. Тоглогчийн зуршлыг
өмнөх тулаануудаас таньж, дараагийн нүүдлийг нь таамаглан «Боссын бодол» самбарт харуулна. Энэ мэдлэгийг
шийдвэртээ ашигласнаар босс илүү олон ялдаг нь туршилтаар батлагдаагүй — [LEARNING.md](experiments/results/LEARNING.md).

Төслийн менежментийн хичээлийн багийн төсөл, 2026.11.09 – 12.10.

## Бүтэц

| Хавтас | Агуулга | Хариуцагч |
|---|---|---|
| `engine/` | Тоглоомын дүрэм: төлөв, нүүдэл, ур чадвар, ээлж. **pygame-гүй.** Тоглоом болон AI хоёулаа үүнийг ашиглана | AI |
| `ai/` | Боссын AI: нөхцөл үнэлэх функц, lookahead, MCTS, уур хилэн, «Боссын бодол»-ын өгөгдөл | AI |
| `game/` | Pygame: дүрслэл, UI, sprite, дуу, «Боссын бодол» самбар, .exe build | GD |
| `learning/` | Тоглолтын log, зуршлын профайл, дараагийн нүүдэл таамаглагч | GD (өмнө нь DQ) |
| `bots/`, `experiments/` | Скриптэй bot тоглогчид, 100 тулааны туршилт, A/B | GD (өмнө нь DQ) |
| `exe/` | Windows .exe гаргах (PyInstaller), release-ийн өмнөх 50 тулааны шалгалт | GD |
| `docs/` | GDD, тэнцвэрийн хүснэгт, төслийн баримт | PM |
| `tests/` | Автомат тест (`pytest`) | Бүгд |

**Дүрэм зөвхөн `engine/`-д байна.** `game/` болон `ai/` дүрмийг дахин бичихгүй. Ингэснээр
босс тооцоолж буй тоглоом, тоглогчийн харж буй тоглоом хоёр үргэлж ижил байна.
Тоон утгыг (HP, хохирол, cooldown) зөвхөн `engine/constants.py`-д өөрчилнө.

## Эхлүүлэх

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

## Тоглоом ажиллуулах (`game/`)

```bash
python -m game                      # эхлэлийн дүр зураг → үндсэн цэс, 60 FPS
python -m game --demo               # илтгэлийн горим: бүх үе нээлттэй, ахиц хадгалагдахгүй (docs/demo.md)
python -m game --skip-intro         # эхлэлийн дүр зураггүй
python -m game --skip-menu          # шууд тоглоом
python -m game --boss-mode eval     # боссын горим: lookahead (default), eval, mcts — цэснээс ч сольж болно
python -m game --placeholder-boss   # ai/ байсан ч түр боссоор тоглох
```

Үндсэн цэс: Тоглох (Dungeon) · Хурдан тулаан: Demon Lord · Босс · Тохиргоо · Удирдлага · Гарах.

- **Dungeon:** 5 давхар × 4 үе, давхар бүр өөрийн сэдэв, мангас, босстой (Slime King, Goblin King,
  Vampire Lord, Legion Commander, Demon Lord). Газрын зураг → тулаан → шагнал (XP, level, олз).
  Level болон item нь HP, хохирлыг өсгөнө. Ахиц `%APPDATA%/OutworldDevourer/save.json`-д хадгалагдана.
  Эхний 19 үед тактикийн AI (`game/enemy_ai.py`), эцсийн 5-4-т суралцдаг `BossAI`.
- **Хурдан тулаан:** гурван баатар эсрэг Demon Lord — нэг тулаан, үр дүнгийн дэлгэцтэй.
- **Тохиргоо:** ерөнхий дуу, хөгжим, эффект, дайсны хурд, «Боссын бодол» самбар, бүтэн дэлгэц.

Тоглоомын үеэр Esc (сонголтгүй үед) — түр зогсолт.

| Үйлдэл | Удирдлага |
|---|---|
| Баатар сонгох | Баатар дээр зүүн товч |
| Очих нүд сонгох | Тодорсон (цэнхэр) нүдэн дээр зүүн товч — дүрийн сүүдэр тэнд харагдана |
| Зөвхөн хөдлөх / хүлээх | Очих нүдэн дээр дахин дарах, эсвэл `W` / Space / «Хөдлөх · Хүлээх» товч |
| Ур чадвар | `1`–`4` эсвэл самбарын товч → бай дээр дарна. Хохирол, «унана» гэдэг нь урьдчилан харагдана |
| Taunt, Imp дуудах | Товчийг дахин дарах эсвэл дүрийн нүдэн дээр дарах |
| Мөсөн ханын чиглэл | `V` / хулганы дугуй |
| Буцах | Баруун товч / Esc — ур чадвар → очих нүд → сонголт гэсэн дарааллаар; сонголтгүй бол Esc түр зогсооно |
| Ээлж дуусгах | `E` / Enter / «Ээлж дуусгах» товч |
| «Боссын бодол» самбар | `Tab` — нээх / хаах (цонх баруун тийш өргөсөж, агшина) |
| Дуу | `M` — асаах / унтраах |
| Дахин эхлэх (тоглолт дууссаны дараа) | `R` эсвэл үр дүнгийн дэлгэцийн «Дахин тоглох» |

Дүр дээрх тэмдэг: цэнхэр тоо — бамбай, `Х2` — хараал (2 ээлж), `T2` — taunt (2 ээлж).
Хулганаа дүр дээр аваачихад түүний ур чадвар, cooldown самбарт харагдана.

Босс нь `BossAI(mode="lookahead")` (`ai/` байхгүй бол түр `PlaceholderBoss`). Боссын шийдвэрийг тусдаа thread-д тооцоолдог (`game/boss_driver.py`),
энэ хугацаанд «Босс бодож байна...» гэж харагдана.

«Боссын бодол» самбар (`game/boss_panel.py`) нь `decision.to_panel()`-ийг харуулна: танисан зуршил,
эхний 3 сонголт (оноо, сонгосон нь, санамсаргүй эсэх), уур хилэн, горим/хугацаа. Доод хэсэгт тоглогчийн
дараагийн нүүдлийн таамаг, хэдэн удаа зөв таасан (`game/prediction.py`).
Түр босс ажиллаж байхад «AI холбогдоогүй» гэсэн тайлбар гарна.

Sprite, дуу: [Kenney](https://www.kenney.nl)-ийн CC0 багц (Tiny Dungeon, RPG Audio, Interface Sounds,
Music Jingles). Хөгжим: OpenGameArt-ийн CC0 — эхлэл (Vampire's Piano, TAD), цэс (Dark Forest Theme,
cynicmusic), тулаан (Battle Theme A, cynicmusic), үр дүн (Cold Silence, Eponasoft).
Бүгд `game/assets/`-д, эх файл бүрийн жагсаалт `game/assets/CREDITS.md`-д. Файл олдохгүй
эсвэл audio төхөөрөмж байхгүй бол тоглоом өнгөт дөрвөлжин, дуугүйгээр үргэлжилнэ.

Сонголтын логик (`game/input.py`), session (`game/session.py`), боссын thread зэрэг нь pygame-гүй,
`tests/test_game_input.py`-д тестлэгдсэн. `tests/test_game_app.py` нь App-ийг дэлгэцгүй (SDL dummy) ажиллуулна.

### `on_action` hook
Хүний болон боссын нүүдэл бүр `GameSession.play()`-ээр дамждаг, нүүдэл бүрийн дараа hook дуудагдана:
```python
from game.app import App
from game.session import GameSession

def on_action(state_before, action, events):
    # state_before.to_dict(), action.to_dict(), events — JSON-д бичихэд бэлэн
    ...

App(GameSession(on_action=on_action)).run()   # эсвэл session.add_hook(fn)
```

## Тоглолтын log (`learning/`)

`python -m game` тоглолт бүрийг `logs/`-д (git-д орохгүй) нэг файл болгон бичнэ. `--log-dir DIR` — өөр хавтас,
`--no-log` — бичихгүй. Формат нь JSON Lines, мөр бүр нэг объект:

```json
{"type": "start", "version": 1, "time": "2026-11-09T15:30:12", "human_side": "heroes", "meta": {"boss": "eval"}, "state": {...}}
{"type": "action", "i": 0, "round": 1, "side": "heroes", "actor": "human", "state": {...нүүдлээс өмнөх...}, "action": {...}, "events": [...]}
{"type": "end", "winner": "heroes", "rounds": 7, "actions": 58, "reason": "game_over"}
```

`reason`: `game_over` (дууссан), `restart` (шинээр эхэлсэн), `menu`, `quit` (дуусаагүй). Мөр бүрийг бичмэгц
flush хийдэг тул тоглоом гэнэт хаагдсан ч бичсэн хэсэг үлдэнэ.

```python
from learning import iter_logs, read_log, replay_check
for path, records in iter_logs("logs", finished_only=True):
    assert replay_check(records)      # log-ийг engine-ээр дахин тоглуулж яг таарч байгааг шалгана
```

### Зуршлын профайл (`learning/profile.py`)

Сүүлийн 20 тулааны log-оос `BossAI(profile=...)`-д өгөх профайл гаргана:

```bash
python -m learning.profile logs          # → logs/profile.json, дэлгэцэнд target_priority, habits
```

- `target_priority` — `ai/`-ийн default хэвээр. Логоос гаргасан эрэмбэ боссыг сулруулсан тул хассан
  ([LEARNING.md](experiments/results/LEARNING.md)). Баатар бүрийн хувь нэмэр `stats.contribution`-д бий.
- `habits` (самбарт, хамгийн ихдээ 4): «Healer-т их найддаг», «Healer Knight-ийн ард нуугддаг»,
  «Knight урд талд түрж тоглодог», «Mage алсаас довтолдог», «Боссыг шууд онилдог», «Imp-үүдийг түрүүлж
  устгадаг», «Taunt-ийг байнга ашигладаг», «Мөсөн ханаар хамгаалдаг», «Ихэнхдээ байрандаа хүлээдэг»,
  «Ээлжээ эрт дуусгадаг».

Тоглоом шинэ тоглолт бүрийн өмнө профайлыг log-оос шинээр гаргаж боссод өгнө (`--profile auto`, default).
`--profile none` — суралцдаггүй босс (A/B туршилтын B бүлэг), `--profile path.json` — тогтмол профайл.
Log-ийн `meta.learned` нь тухайн тулаанд босс профайлтай байсан эсэхийг тэмдэглэнэ.

## Bot тоглогчид (`bots/`)

Өөр өөр зуршилтай тоглогчийг дуурайдаг скриптэй bot-ууд (профайл, 100 тулааны туршилтад):
`random`, `greedy`, `healer_reliant`, `mage_reliant`, `aggressive`, `cautious`.

```python
from bots import HERO_BOTS, play_match
from game.boss_driver import PlaceholderBoss      # эсвэл ai.BossAI(...)
r = play_match(HERO_BOTS["cautious"](seed=1), PlaceholderBoss(seed=1), logger=None)
r.winner, r.rounds, r.boss_hp
```

## Туршилт (`experiments/`)

```bash
python -m experiments --games 100 --boss lookahead   # эсвэл eval, mcts, placeholder (түр босс)
```

1. **Үндсэн:** суралцаагүй босс vs 6 bot, 100 тулаан — ялалтын хувь, тулааны урт, боссын үлдсэн HP.
2. **A/B:** bot бүрийн 5 тулааны log-оос профайл сургаад, суралцсан (A) ба суралцаагүй (B) боссыг
   **ижил seed**-ээр 100 + 100 тулаанд харьцуулна. Ялгааны 95% интервал — paired bootstrap.
3. **Тэнцвэр:** `engine/constants.py`-г өөрчлөхгүйгээр утгыг зөвхөн туршилтын процесст түр сольж
   (боссын HP ×0.8, ×0.7, баатруудын HP ×1.25, Хар дөл ×0.75, Тамын галын cooldown +1, ...) тус бүрт 100 тулаан.
4. **Таамаглагч:** bot бүрийн 30 тулааны log-ийн 70%-иар сургаж, 30%-иар top-1/top-3 нарийвчлал; хүний
   log (`--human-logs logs`) байвал leave-one-game-out; `predict()`-ийн хурд.

**Эцсийн дүгнэлт:** босс суралцаж илүү ялдаг нь батлагдаагүй — [LEARNING.md](experiments/results/LEARNING.md),
дээд хязгаарын туршилт `python -m experiments.strategy_bound`.

Гаралт: `experiments/results/REPORT.md` (монгол тайлан, PM-ийн дүгнэлттэй), `games.csv` (тулаан бүр),
`profiles.json`, `predictor.json`. Seed тогтмол тул дахин ажиллуулахад ижил дүн гарна.

### Дараагийн нүүдэл таамаглагч (`learning/predictor.py`)

Тоглогчийн дүр бүрийн дараагийн нүүдлийг (ур чадвар, бай) гэсэн ангиар таамаглана. Тоглоом таамгийг
«Боссын бодол» самбарт харуулна (`game/prediction.py`). Боссын шийдвэрт өгөхгүй: туршилтаар боссыг
сулруулсан (LEARNING.md, 3-р хэсэг). `BossAI(predictor=...)`-д өгөх боломж API-д хэвээр.

```python
from learning.predictor import MovePredictor, predictor_from_logs
mp = predictor_from_logs("logs")                 # эсвэл MovePredictor().fit(games)
mp.top_k(state, "healer", k=3)                   # [("heal", "mage"), ("shield", "knight"), (None, None)]
mp(state, "healer", actions)                     # actions-тэй ижил урттай жин — BossAI(predictor=...) хэлбэр
```

```bash
python -m learning.predictor logs                # → logs/predictor.json
```

Нөхцөлт logit загвар: анги бүрийн оноо = heuristic (шууд үр ашиг HP-ээр) + сурсан жингүүд (дүр × ур
чадвар, байны төрөл, байны HP-ийн бүлэг). Өгөгдөл бага үед heuristic руу зөөлөн буцна. `predict()` дотор
`next_state()` хэрэглэхгүй — нэг дуудлага ≈0.015 мс.

## Windows .exe (`exe/`)

```bash
python -m pip install -r exe/requirements-build.txt
python -m exe.stress                       # 50 тулааныг App-аар дараалан тоглуулна — алдаа 0 байх ёстой
python -m exe.build                        # build/exe/dist/OutworldDevourer.exe + туршигчдын zip
python -m exe.build --ai <хавтас>          # өөр хувилбарын ai/ багцтай хавтас өгөх
```

- `exe.build` нь PyInstaller-ээр нэг файлтай `.exe` хийж, түүнийг дэлгэцгүй (SDL dummy) 300 кадр
  ажиллуулж шалгана (гарах код, log, босс түр биш эсэх), дараа нь `УНШ_README.txt`-тэй zip болгож
  SHA-256-г хэвлэнэ. Хувилбар нь `game/__init__.py`-ийн `__version__`.
- `exe/launcher.py` — exe-ийн эхлэх цэг: log `%APPDATA%/OutworldDevourer/logs`-д, алдаа гарвал
  `crash.log` бичиж цонхоор мэдэгдэнэ.
- Шалгалт, stress нь түр хавтас ашигладаг — тоглогчийн жинхэнэ ахиц, тохиргоонд хүрэхгүй.
- GitHub release: zip-ийг release-ийн «Assets»-д хавсаргана, SHA-256-г тайлбарт бичнэ.

## `engine` API (GD-д зориулав)

```python
from engine import GameState, legal_actions, apply, END_TURN

s = GameState.new_game()          # эхлэх байрлал
acts = legal_actions(s)           # одоогийн талын боломжит бүх нүүдэл (+ END_TURN)
events = apply(s, acts[0], validate=True)   # s-ийг өөрчилнө, үйл явдлын жагсаалт буцаана
s.is_over, s.winner               # winner: "heroes" | "demons" | "draw" | None
```

### Ээлж
- Эхлээд `heroes`, дараа нь `demons`. Хоёул нүүвэл нэг round (`s.round`). 40 round-оос хэтэрвэл тэнцээ.
- Өөрийн ээлжинд **амьд дүр бүр нэг `Action`** хийнэ. Дарааллыг тоглогч сонгоно.
- Бүх дүр нүүсний дараа ээлж автоматаар солигдоно. `END_TURN` нь үлдсэнийг алгасна.

### `Action` = хөдлөх + нэг ур чадвар
| Талбар | Утга |
|---|---|
| `unit` | `"knight"`, `"mage"`, `"healer"`, `"demon_lord"`, `"imp1"`, `"imp2"` |
| `dest` | Хөдөлсний дараах нүд `(x, y)`. Хөдлөхгүй бол одоогийн нүд. `y=0` дээд эгнээ |
| `skill` | Ур чадварын id эсвэл `None` (зөвхөн хөдлөх / хүлээх) |
| `target` | Бай нүд. Taunt, Imp дуудахад `None` |
| `target_uid` | Нэг байтай ур чадварын бай дүр |
| `variant` | Мөсөн хана: `0` хэвтээ `(x,y),(x+1,y)`, `1` босоо `(x,y),(x,y+1)` |
| `leap` | `True` бол `dest` руу Сүүдрийн үсрэлтээр очно (Demon Lord) |

**UI-д зөвлөмж:** тоглогч дүр сонгоход `unit_actions(s, unit)`-аас тухайн дүрийн нүүдлүүдийг ав.
Хөдөлж болох нүд = `{a.dest for a in ...}`, тухайн нүднээс хэрэглэж болох ур чадвар = `a.dest == сонгосон нүд`
байх нүүдлүүд. Ингэвэл UI өөрөө дүрэм шалгах шаардлагагүй.

### Үйл явдал (events) — анимаци, log-д
`apply()` dict-үүдийн жагсаалт буцаана. `type`:
`move` (`unit, from, to, leap`), `skill` (`unit, skill, target, target_uid`),
`damage` (`src, dst, amount, absorbed, hp`), `death` (`unit`), `heal` (`src, dst, amount`),
`shield`, `curse` (`src, dst, turns`), `taunt` (`src, targets, turns`), `wall` (`src, cells, turns`),
`summon` (`src, spawned`), `turn_end`, `turn_start` (`side, round`), `game_over` (`winner, round`).

### Хадгалах, хуулах
- `s.clone()` — хурдан гүн хуулбар (AI simulation).
- `s.to_dict()` / `GameState.from_dict(d)`, `a.to_dict()` / `Action.from_dict(d)` — JSON log, save.
- `s.render()` — debug-д зориулсан текст зураг.

### Дүрмийн нарийн хэсэг
- Зай = Manhattan. Хөдөлгөөн 4 чиглэлд, дүр болон мөсөн хана хаана.
- Cooldown: `1` = ээлж бүр, `2` = хоёр ээлж тутам. Тал бүрийн ээлж эхлэхэд буурна.
- Хараал: бай өөрийн 2 ээлжийн турш эдгэрэл авахгүй. Taunt: дайснууд дараагийн 2 ээлжид
  нэг байтай ур чадвараа Knight хүрэх зайд байвал зөвхөн Knight руу чиглүүлнэ.
- Мөсөн хана боссын 2 ээлжийг хаана. Бамбай дараагийн 20 хохирлыг шингээнэ.
- Imp дуудах: үхсэн Imp-үүдийг боссын хажууд бүтэн HP-тэй сэргээнэ (хамгийн ихдээ 2). Тэр ээлжид нүүхгүй.
- `s.boss_enraged` — HP < 30%. Уур хилэнгийн зан төлөвийг AI шийднэ.

PDF-д тодорхойгүй байсан утгыг (тоглолтын дээд ээлж, ур чадварын зай, cooldown, эхлэх байрлал) AI Engineer
тавьсан. Тэдгээр нь бүх тэнцвэрийн туршилтад ашиглагдаж, эцсийн хувилбарт хэвээр үлдсэн (`constants.py`-ийн тайлбар).

## `ai` API (GD-д: тоглоомд нэгтгэх)

```python
from ai import BossAI

boss = BossAI(profile=None)              # profile: зуршлын профайл (dict, learning/profile.py), None = суралцдаггүй
                                         # mode="lookahead" (default, ~20 мс), "mcts" (~1 сек), "eval" (~7 мс)
# боссын ээлж ирэхэд:
decision, events = boss.play_turn(state) # state-ийг шууд өөрчилнө, events-ээр анимаци хийнэ
panel = decision.to_panel()              # «Боссын бодол» самбар
```

`panel` жишээ:
```python
{"habits": ["Healer-т их найддаг (эдгээлт 8/тулаан)"],
 "options": [{"label": "Сүүдрийн үсрэлт → Хар дөл Mage-т", "score": 0.57, "chosen": True},
             {"label": "Сүүдрийн үсрэлт → Тамын гал (Mage)", "score": 0.54, "chosen": False},
             {"label": "Хар дөл Mage-т", "score": 0.53, "chosen": False}],
 "enraged": False, "random_pick": False, "ms": 21, "mode": "lookahead"}
```
Хурдан хэмжих: `python -m ai.bench --games 20 --heroes greedy -v`.

### Профайлын формат (`learning/` → `ai/`)
```json
{"target_priority": {"knight": 1.0, "mage": 1.2, "healer": 1.8},
 "habits": ["Healer-т их найддаг (эдгээлт 8/тулаан)", "Healer Knight-ийн ард нуугддаг"]}
```
`target_priority` — баатар бүрийн аюулын түвшин (default 1.0 / 1.0 / 1.0, `ai/evaluate.py`). Өндөр бол босс түүнийг
түрүүлж онилно. `learning/profile.py` үүнийг default-аар үлдээдэг: log-оос гаргасан эрэмбэ боссыг сулруулсан.
`habits` — самбарт харуулах мөрүүд.

### Таамаглагч (`learning/` → `ai/`)
Босс тоглогчийн хариу нүүдлийг таамаглахдаа гаднаас өгсөн таамаглагчийг ашиглаж болно:
```python
def predictor(state, unit_uid, actions) -> list[float]:   # len == len(actions), магадлал/жин
    ...
boss = BossAI(profile=profile, predictor=predictor)
```
Өгөхгүй бол `GreedyHeroModel` ашиглана: баатрууд шунахай тоглоно гэж таамаглана.
`lookahead` горимд таамаглагчийг `PredictorHeroModel`-оор, `mcts` горимд rollout-д ашиглана.
Тоглоом (`game/app.py`) боссод таамаглагч өгдөггүй: сургасан таамаглагчтай босс 62.0%-иас 45.3% болж суларсан.
Горимуудын харьцуулалт, туршилтын дүн: [`docs/ai.md`](docs/ai.md).

**Анхаар:** `mcts` горимд шийдвэр ~1 секунд үргэлжилнэ. UI царцахгүйн тулд `boss.decide()`-г
тусдаа thread-д ажиллуулж, хооронд нь «Босс бодож байна...» харуулна. Дараа нь
`decision.actions`-ийг нэг нэгээр нь `apply()` хийж анимацлана.
