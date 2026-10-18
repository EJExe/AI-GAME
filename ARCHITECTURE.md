# ChumBell — структура проекта

## Контент

- `Blueprints/Characters` — персонаж игрока и общая логика персонажей.
- `Blueprints/Components` — переиспользуемые компоненты: здоровье, бой, взаимодействие.
- `Blueprints/Enemies` — базовый враг и его специализации.
- `Blueprints/Interactables` — огонь, врата, печати, ключи и другие объекты уровня.
- `AI` — Blackboard, Behavior Tree, задачи и сервисы ИИ.
- `Animations` — анимационные Blueprint, Montage и Notify.
- `Maps` — уровни; Day 1 создаёт `L_Prototype`.
- `Materials`, `VFX`, `Audio` — визуал, эффекты и звук.
- `Data` — Data Asset, Data Table и SaveGame.
- `UI` — виджеты интерфейса, начиная с `WBP_PlayerHUD`.

## Именование

- `BP_` — Actor / Character Blueprint; `BPC_` — Actor Component.
- `WBP_` — UMG Widget; `BPI_` — Blueprint Interface.
- `BT_`, `BB_` — Behaviour Tree и Blackboard.
- `L_` — карта; `DA_`, `DT_`, `SG_` — Data Asset, Data Table, SaveGame.
