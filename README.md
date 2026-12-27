# ActionField — 2D top-down командный шутер (Defold 1.13)

Проект создан в `D:\2D_proj\ActionField\ActionFieldProject` по `Введение.txt`.

## Что сделано

**Шаг 1 — ассеты.**
* `tools/generate_assets.py` (+ `art_common.py`, `art_chars.py`, `art_weapons.py`, `art_env.py`) — генератор на Python/Pillow. Запуск: `python tools/generate_assets.py`.
  * `assets/images/` — 66 PNG (64x64 персонажи, 128x40 оружие (рисунок ствола сдвинут вперёд, к рукам), 64x64 тайлы, 2560x1600 пол арены):
  * Игрок (синие): `player_idle.png`, `player_walk_1..4.png`, `player_shoot_1..2.png` — вид сверху, противогаз, бронежилет с подсумками.
  * Враги (красные) и союзники (синие): `enemy_runner_1..4`, `enemy_tank_1..4`, `enemy_shooter_1..4`, `ally_runner_1..4`, `ally_tank_1..4`, `ally_shooter_1..4`.
  * Оружие (реальные прототипы): `weapon_knife` (M9), `weapon_pistol` (Glock 17), `weapon_dual` (2× Beretta M9), `weapon_rifle` (AK-47), `weapon_smg` (MP5), `weapon_shotgun` (Remington 870), `weapon_sniper` (AWP), `weapon_revolver` (Colt Python), `weapon_machinegun` (M249), `weapon_grenade` (M67).
  * Эффекты: `bullet.png`, `muzzle_flash_1..2.png`, `hit_spark_1..3.png`, `explosion_1..4.png`, `grenade.png`.
  * Айтемы: `item_medkit.png`, `item_ammo.png`, `item_grenade.png`, `item_armor.png`, `item_helmet.png`.
  * Окружение: `tile_floor.png`, `tile_floor_2.png`, `tile_wall.png`, `tile_crate.png`, `tileset.png` (4 тайла 64x64), `arena_floor.png` (пол арены с базами), `base_blue.png`, `base_red.png`, `crosshair.png`.
* `assets/main.atlas` — все спрайты и анимации: `player_idle`, `player_walk`, `player_shoot`, `enemy_*_walk`, `ally_*_walk`, `muzzle_flash`, `hit_spark`, `explosion`.
* `assets/tileset.tilesource` — тайлсорс для `tileset.png` (анимации `floor`, `wall`, `crate`).

**Шаг 2 — код и ввод.**
* `input/game.input_binding`: WASD, ЛКМ — огонь, R — перезарядка, 1–9 и 0 (слоты 1–10), колесо мыши — следующее/предыдущее оружие.
* `scripts/weapon_data.lua` — таблица 10 стволов: `fire_rate`, `damage`, `spread_angle`, `pellets`, `bullet_speed`, `mag_size`, `reload_time`, `reserve_max`, `auto`, `muzzle_x/y`.
* `scripts/weapon_system.lua` — инвентарь, переключение, магазин/запас, перезарядка, скорострельность, разброс.
* `scripts/player.script` — движение WASD, прицел по курсору, стрельба из дула через `factory.create()` (разброс и дробь по `pellets`), нож, граната, анимации `sprite.play_flipbook`, урон/броня/шлем, подбор предметов, смерть и респаун.
* `scripts/bullet.script` — пули (рейкаст «стена/юнит» за кадр), гранаты (отскок, фитиль, урон по площади), искры попадания.
* `scripts/fx.script` — одноразовые эффекты (`muzzle_flash`, `hit_spark`, `explosion`) с автоудалением по `complete_function` в `sprite.play_flipbook`.
* `scripts/enemy.script` + `scripts/enemy_data.lua` — единый ИИ: `runner` (быстрый, слабый, ближний бой), `tank` (медленный, 250 HP, сильный удар), `shooter` (держит дистанцию 300 px, стреляет при прямой видимости). Плавный поворот, скольжение вдоль стен (dynamic-тело с `locked_rotation`), красная вспышка `go.set("#sprite", "tint", ...)` на 0.1 с. Этот же скрипт управляет синими союзниками.
* `scripts/wave_manager.script` — строит карту по `map_data.lua`, спавнит игрока, союзников, айтемы, базы и волны красных. Волны растут: 4 → 5 → 6 → 5 бойцов, +7% HP и +5% урона за волну, спавн вне камеры (точки у красной базы). Красный резерв — 20 бойцов, синий резерв — 8 респаунов.
* `scripts/base.script` — захват баз (радиус 110 px, 11 сек, зона с обеими командами «оспорена», без атакующих прогресс спадает).
* `scripts/pickup.script`, `scripts/wall.script`, `scripts/camera.script` (камера за игроком + HUD-лейблы), `scripts/crosshair.script`, `scripts/world.lua` (общий реестр юнитов/айтемов/баз, общий Lua-стейт включён в `game.project`).
* `game.project` — окно 1280×720, 60 fps, физика 2D без гравитации, `max_collision_object_count = 1024` (стен на карте больше 128), общий Lua-стейт (`shared_state = 1`).
* `scripts/map_data.lua` + `tools/design_map.py` — арена 40×25 тайлов (2560×1600): синяя база слева, красная справа, блоки, ящики, 4 синих и 4 красных споуна, 10 айтемов; проверено, что все точки достижимы (0 недостижимых клеток).

**Командный режим.**
* Синие: игрок + 3 ИИ-союзника (shooter, runner, tank). Красные: волны ИИ (runner, shooter, tank).
* Победа синих: уничтожена вся красная команда (все волны) ИЛИ захвачена красная база.
* Победа красных: уничтожена вся синяя команда ИЛИ захвачена синяя база.
* Красные идут захватывать синюю базу, если живых синих бойцов нет.

## Шаг 3 — как запустить в Defold

Все `.go` и `main.collection` уже сгенерированы скриптом `build_defold_files.py` и проверены сборкой Bob, поэтому вручную собирать объекты не нужно.

1. Запустите `D:\Def\Defold-x86_64-win32\Defold\Defold.exe`.
2. `File → Open Project...` → выберите `D:\2D_proj\ActionField\ActionFieldProject` → `Open Project`.
3. `Project → Build` (или `F5` Build and Run). Окно игры 1280×720, не растягивайте его — прицел считает координаты мыши в этом масштабе.
4. В редакторе должны открыться:
   * `main/main.collection` — два инстанса: `manager` (`/main/manager.go`) и `camera` (`/main/camera.go`).
   * `main/manager.go` — скрипт `/scripts/wave_manager.script` и фабрики: `floor_factory`, `crosshair_factory`, `base_factory`, `wall_factory`, `pickup_factory`, `player_factory`, `enemy_factory`.
   * `main/player.go` — скрипт `/scripts/player.script`, `sprite` (`player_idle`), `weapon_sprite` (`weapon_pistol`, позиция 14,-4,0.1), `collisionobject` (Dynamic, Sphere 20, group `player`, mask `walls`, locked rotation), фабрики `bullet_factory`, `fx_factory`.
   * `main/enemy.go` — скрипт `/scripts/enemy.script`, `sprite` (`enemy_runner_walk`), `collisionobject` (Dynamic, Sphere 20, group `enemy`, mask `walls`), фабрики `bullet_factory`, `fx_factory`.
   * `main/bullet.go` — скрипт `/scripts/bullet.script`, `sprite` (`bullet`), `fx_factory`.
   * `main/fx.go` — скрипт `/scripts/fx.script`, `sprite` (`muzzle_flash`).
   * `main/wall.go` — скрипт `/scripts/wall.script`, `sprite` (`tile_wall`), `collisionobject` (Static, Box 32×32×10, group `walls`, mask `player`, `enemy`).
   * `main/base.go`, `main/pickup.go`, `main/floor.go`, `main/crosshair.go`, `main/camera.go` (камера ортопроекционная + лейблы HUD `label_hp`, `label_status`, `label_weapon`, `label_banner`, `label_cap`, `label_hint`).

Если захотите пересоздать объекты вручную или перегенерировать файлы: `python build_defold_files.py`, затем `Project → Reload Project`.

## Управление

| Клавиши | Действие |
|---|---|
| W A S D | движение |
| Мышь | прицел (курсор = перекрестие) |
| ЛКМ | огонь (автоматы/ПП/пулемёт — удержание, остальное — по клику) |
| R | перезарядка |
| 1…9, 0 | слоты оружия: 1 нож, 2 Glock 17, 3 Dual M9, 4 AK-47, 5 MP5, 6 Remington 870, 7 AWP, 8 Colt Python, 9 M249, 0 M67 |
| Колесо мыши | следующее / предыдущее оружие |

## Оружие

| Слот | Оружие | Прототип | Урон | Скорострельность (выстр/с) | Разброс | Дробинок | Скорость пули | Магазин | Перезарядка |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Knife | M9 bayonet | 55 | 1.8 | — | 1 | — | ∞ | — |
| 2 | Glock 17 | Glock 17 | 24 | 6.25 | 1.8° | 1 | 1300 | 17 | 1.4 с |
| 3 | Dual M9 | 2× Beretta M9 | 20 | 7.1 | 3.5° | 2 | 1300 | 30 | 2.0 с |
| 4 | AK-47 | AK-47 | 28 | 10.5 | 3.0° | 1 | 1500 | 30 | 1.9 с |
| 5 | MP5 | MP5 | 17 | 14.3 | 4.5° | 1 | 1400 | 30 | 1.6 с |
| 6 | Remington 870 | Remington 870 | 13×8 | 1.2 | 11° | 8 | 1100 | 6 | 2.3 с |
| 7 | AWP | AWP | 130 | 0.8 | 0.25° | 1 | 2600 | 5 | 2.6 с |
| 8 | Colt Python | Colt Python | 58 | 2.1 | 1.4° | 1 | 1700 | 6 | 1.9 с |
| 9 | M249 | M249 SAW | 24 | 13.3 | 5.0° | 1 | 1600 | 100 | 3.6 с |
| 0 | M67 Grenade | M67 | 110 (по области) | 1.1 | — | 1 | 620 | 1 | 0.6 с |

## Айтемы

* `medkit` — +45 HP; `ammo` — полный запас патронов; `grenade` — +2 гранаты; `armor` — +50 брони (гасит половину урона, пока не кончится); `helmet` — −20% получаемого урона. Айтем исчезает на 14 секунд после подбора.

## Проверка

```bash
# ассеты (нужен Python 3 + Pillow)
python tools/generate_assets.py
# объекты и коллекция
python build_defold_files.py
# headless-сборка движком Defold (bob)
java -cp "D:/Def/Defold-x86_64-win32/Defold/packages/defold-f735c12192bf95684e6ae1ae27c400b8170fc6d8.jar" com.dynamo.bob.Bob --root "D:/2D_proj/ActionField/ActionFieldProject" build
```

Сборка Bob проходит без ошибок (собраны скрипты, атлас, тайлсорс, `.go` и `main.collection`).

## Статус проверки (Defold 1.13.0)

Проект открыт в редакторе Defold 1.13.0, собран и запущен (`Project → Build`), ошибок сборки и ошибок в консоли движка нет. В игре проверено:

* движение WASD и следование камеры;
* прицел по курсору (перекрестие, поворот бойца и оружия);
* стрельба: трассеры, вспышка дула, искры попадания, трата патронов; автоматический огонь у AK-47, MP5, M249;
* перезарядка по R с индикатором `RELOADING %` и пополнением магазина из запаса;
* переключение оружия клавишами 1–0 и колесом мыши (Glock 17, MP5, M249, AWP, Colt Python, M67 и др.);
* граната: полёт, взрыв, урон по площади;
* волны врагов 1–4 (runner, shooter, tank), рост числа и урона, поражение `DEFEAT - BLUE TEAM ELIMINATED`;
* захват базы: стояние в зоне красной базы без защитников заполняет `RED BASE` до 100% и завершает матч баннером `VICTORY - RED BASE CAPTURED` (проверено при временно задержанной первой волне, правка отменена).

Исправлено по итогам запуска: скорость тела теперь задаётся через `go.set("#collisionobject", "linear_velocity", ...)` (функции `physics.set_linear_velocity` в Defold 1.13 нет); в `camera.script` вызов HUD объявлен локально до `update`; в `game.project` поднят лимит коллизий (`max_collision_object_count = 1024`); в `camera.go` камера-компонент переименована в `camera_component` (совпадала с id скрипта `camera`).

### Повторная проверка: ходьба и оружие

* Ходьба: при удержании клавиши `on_input` в Defold 1.13 каждый кадр присылает `pressed = false` и `value = 1`, поэтому `self.keys.* = action.pressed` сбрасывало движение через кадр. Теперь клавиши читаются через `(action.value or 0) > 0.5`.
* Скорость тел Box2D ограничена ~120 px/с (2 единицы за шаг), поэтому игрок и ИИ двигаются вручную: `world.move_unit(pos, dx, dy, radius)` в `scripts/world.lua` проверяет круг против тайлов стен по осям отдельно (скольжение вдоль стены). Проверено: 265 px/с, остановка у стены, скольжение вдоль неё.
* Оружие: спрайты стволов теперь 128x40, рисунок сдвинут вперёд так, что рукоять в руках, а ствол перед бойцом; `weapon_sprite` закреплён в точке (28, -4) и не перекрывает модель. `muzzle_x` в `weapon_data.lua` обновлён под видимый срез ствола; `weapon_system.muzzle_position` ограничивает вылет пули лучом от центра бойца, чтобы не стрелять сквозь стену вплотную.
