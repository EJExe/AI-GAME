# ChumBell / МОР

Прототип игры на Unreal Engine 5.8: бой, скрытность, враги и спутница Эльза.
Игровая логика реализована преимущественно в Blueprint.

Подробный перенос на другой ПК, проверка зависимостей и первый запуск:
[SETUP_ON_NEW_PC.md](Docs/SETUP_ON_NEW_PC.md). Исходная версия движка — **5.8.2**.

## Получение проекта

Установите Git LFS до клонирования:

```powershell
git lfs install
git clone --recurse-submodules https://github.com/EJExe/AI-GAME.git
cd AI-GAME
git lfs pull
```

Откройте `ChumBell.uproject` в Unreal Engine 5.8. Проект использует плагины,
перечисленные в `.uproject`; на другой машине должны быть доступны соответствующие
плагины движка. VibeUE подключён в `Plugins/VibeUE` как Git submodule с закреплённой
версией из исходного MIT-репозитория. Если проект уже клонирован без submodules:

```powershell
git submodule update --init --recursive
```

Для сборки этого плагина на Windows может потребоваться C++ toolchain Visual Studio.
Сгенерированные бинарники и кэши в репозиторий не входят.

## Уровни

- `Content/Maps/L_Sewer_Junction02.umap` — актуальный greybox канализации, патрули и лучники.
- `Content/Maps/L_Sewer_Greybox.umap` — предыдущий вариант канализации.
- `Content/Maps/L_Level01_BellCourtyard.umap` — исходный тестовый уровень.

Уровни открываются через Content Browser → Maps. Документация находится в `Docs`,
описание структуры — в `ARCHITECTURE.md`.

## Работа с версиями

`.uasset`, `.umap` и исходные медиа хранятся через Git LFS. Перед коммитом сохраните
изменения в Unreal. `Saved`, `Intermediate`, `DerivedDataCache`, `Binaries`, локальные
бэкапы и настройки MCP намеренно исключены. Внешние документы рабочего стола и
установленный движок не являются частью репозитория.

`Scripts` содержит редакторские инструменты генерации и проверки. Не запускайте
скрипты перестройки уровней поверх ручных правок без отдельной резервной копии.
