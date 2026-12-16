# Lost Factory Ideas 1.0.0 / Фабрика, которую мы потеряли 1.0.0

## Files / Файлы

| File | Role | SHA-256 |
| --- | --- | --- |
| `Lost-Factory-Ideas-v1.0.0.zip` | VCMI runtime / Игровой мод | `f073b2108209f3bb00e95da19d9a2b37d6af5b810218f1225ef8cdce02763909` |
| `Lost-Factory-Ideas-v1.0.0-Blender.zip` | Separate editable models / Отдельные модели Blender | `d7f601daa5e65b464428533ae8d1dc46c7e9de97ea881ea4594704c0162b39a7` |
| `Sapper-Course-12-mines-4x.png` | Actual earlier battle capture, 3200 × 2400 / Кадр боя из прежней сборки | `5560ffd0ee18f0aa8e6a8ae6cf38b615b14ee3587dd099c99a6a2ebfee030069` |
| `Factory-with-Gliders-4x.png` | Factory lineup, 3200 × 2384 / Состав Фабрики | `e8ff29c60bcaabc449537ef5ce664325de0ad55dbabf4540b01be971131da2bf` |
| `One-hex-4x.png` | Size comparison, 2848 × 1672 / Сравнение размера | `6185124eb603c3cc9c5ba5135133bf86ab5e63a6e216fcabe808b3a7f566da04` |

The playable archive has 47 files rooted at `lostfactory/mod.json`; `lostfactory/Content` contains authored art/sounds, config, Lua and EN/RU translations. No README inside the runtime ZIP. The separate Blender archive has `glider.blend`, `glider.json`, `sapper.blend`, `sapper.json` and a bilingual README. No test maps, retail archives, private fixtures or models are included in the playable ZIP.

В игровом архиве 47 файлов. В корне мода находится `lostfactory/mod.json`, а в `lostfactory/Content` — графика, звуки, настройки, Lua и переводы. Модели Blender и документация лежат в отдельном архиве; в игровом ZIP нет тестовых карт или файлов оригинальной игры. Скриншоты увеличены ровно в четыре раза без сглаживания. Это не новые HD-спрайты и не кадры теста специализации Фредерика.

## Scope / Состав

- Glider and Sapper Glider replace the recruitable tier-IV Automatons in Factory towns and the existing adventure-map Manufactory. Existing standalone Automaton units, IDs, non-roster map stacks and hero starting armies stay unchanged. Do not enable both the standalone Glider and Lost Factory mods.
- Todd keeps Basic Wisdom, Basic Tactics, his spellbook and starting army. His existing tier-IV specialty curve targets Glider and its upgrade.
- Frederick remains campaign-only, with his original army, skills, spells and ID. His Automaton explosion modifier is disabled. Sapper Gliders on his side plant mines at Expert mastery; these receive +5% raw mine damage per hero level, rounded up. His ordinary Land Mine spell and other heroes are unchanged. Standard Linux HotA package base stock used 3% Automaton explosion scaling; this mod uses the agreed canonical 5% rate even with optional Hero Balance.
- Планёр и планёр-сапёр заменяют только доступных для найма автоматонов 4-го уровня в Мануфактуре. Тодд сохраняет исходные навыки и армию, но специализируется на обоих планёрах. Фредерик остаётся героем кампании: его планёры-сапёры ставят мины экспертного уровня, а их урон растёт на 5% за уровень героя с округлением вверх. Обычное «Минное поле» не меняется.

## Verification / Проверка

- Unmodified Linux client `VCMI 1.8.0.4255aa3`, Mesa-free headless mode, HotA `1.8.005`. All content registered and both stock hero IDs resolved. Extra HotA Hero Balance profile loaded with the Lost Factory patches applied after official balance patches.
- Two uninstrumented full AI battles, with an ordinary control hero and with Frederick, respectively, registered Sapper mine placements and finished. A diagnostic-only logging line in a disposable copy observed Frederick at level 1 / 1 Spell Power yield Expert mastery and exactly 116 raw damage before target adjustments. The diagnostic-only processes later showed a CLI shutdown fault after the victory message; the uninstrumented sessions exited cleanly.
- Seven actual-Lua assertions with a mocked host include 116 raw damage at level 1 / 1 Spell Power, 220 at level 20 / 1 Spell Power, and 260 at level 20 / 3 Spell Power with Expert Fire, with no duplicated bonus. The normal-hero cases retained the stock contact trigger. No direct in-game level-20 damage or manual hero Land Mine comparison was verified on this release; neither the graphical launcher nor Mac was exercised.
- Архив и ресурсы проверены в VCMI Linux; с Фредериком и контрольным героем прошли автоматические бои с установкой мин. Числа для 20-го уровня проверены в Lua, а не в живом бою. Графический лаунчер и macOS не проверялись.
