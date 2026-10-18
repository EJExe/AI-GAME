# МОР MVP Implementation Plan

## Scope

The MVP is a 20 to 30 minute single-player isometric action RPG for Windows. The vertical slice runs from prison cells to Silent Ford. The player must use one stealth option, one Elsa tool, and one deliberate response to a telegraphed heavy attack.

## Existing protected prototype

- `BP_PlayerCharacter_TopDown` is the working player movement and camera prototype.
- `BP_CameraOcclusionManager` is the working obstacle fade system.
- Existing Enhanced Input assets remain the input foundation.

Do not rename, move, or replace these assets outside Unreal Editor. Integrate new components with them through Blueprint components, interfaces, and event dispatchers.

## Target content structure

```
Content/
  Core/              GameInstance, GameMode, PlayerController, interfaces, enums, structs
  Characters/
    Player/          BP_Anselm, animation, movement, combat, stealth components
    Companion/       BP_Elsa, command and ability components
    Enemies/         BP_Enemy, child enemies, AI controllers
  Combat/            weapon traces, shield, damage, telegraphs, Pursuer
  Stealth/           grass, cover, noise, scent, patrol helpers
  AI/                blackboards, behavior trees, tasks, services
  Interactables/     braziers, gates, locks, crawlspaces
  Data/              primary data assets, data tables, curves, save games
  Levels/            six MVP zones and test maps
  UI/                HUD, Elsa command wheel, prompts
  Dev/               isolated test maps and debug assets, excluded from Shipping
```

## Technical boundaries

- Blueprint first. Introduce C++ only after profiling proves a Blueprint bottleneck.
- Use Blueprint Interfaces and event dispatchers between systems; avoid hard references to level actors.
- Put tuning values in Data Assets or Data Tables, never in level graphs.
- Keep the player character responsible for intent and state only. Put reusable logic in actor components.
- Use collision channels and gameplay tags for damage, interaction, visibility, noise, and faction filtering.
- The world may have at most six active combatants and one Pursuer.

## Build order

1. Integrate combat state and stamina into the protected player prototype.
2. Create one enemy and validate the combat loop in a dedicated test arena.
3. Add telegraphed attacks and directional shield blocking.
4. Add the stealth perception loop and one combat-or-stealth encounter.
5. Add Elsa's command state and one ability at a time.
6. Build six greybox zones only after the core encounter is stable.
7. Add checkpoints, death, the single Pursuer, HUD, audio, VFX, then optimize and package.

## Decisions to make before content production

- Create `L_PrisonCells` and make it the default map only once it is playable. The project currently starts in `L_Level01_BellCourtyard`, so changing the default now would create a broken start.
- Keep imported ThirdPerson and LevelPrototyping packs until a reference audit in Unreal Editor. Delete or relocate only assets with zero references.
- Use Git LFS for `uasset` and `umap` files before the first commit.
