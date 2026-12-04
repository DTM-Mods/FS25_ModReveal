# In game (USE)
What each active mod and DLC has in the current savegame: its store items, and how many vehicles (pallets
included), buildings and hand tools from it are in the game, and how many of those are the player's. Everything is
matched by the mod the object came from (its `customEnvironment`).

## Counting
- **USE-010** Store items (the list `g_storeManager:getItems()` returns, read in its order), vehicles and pallets
  (`vehicleSystem.vehicles`), buildings (`placeableSystem.placeables`) and hand tools (`handToolSystem.handTools`)
  are counted per mod by their `customEnvironment`; objects without one (the base game) or that aren't tables are
  not counted, and a missing manager or system is skipped.
- **USE-011** In game is the sum of a mod's vehicles, buildings and hand tools; its store items don't count.
- **USE-012** On a player's game an object is "yours" when its `getOwnerFarmId()` is the player's farm
  (`g_currentMission:getFarmId()`); nothing is "yours" on a dedicated server, for the spectator farm (0), or for an
  object without an owner. For the spectator farm the mod counts no "yours" at all, as on a dedicated server: the
  files and the details don't mention it (FILE-023, FILE-032, WIN-082).
- **USE-013** A mod remembers the names of its first 8 store items that show in the shop (`showInStore` isn't
  false) and have a name, in the store's order.
- **USE-014** A mod has nothing in game (tag NOTHING IN GAME) when it is active, not a DLC, not the map being
  played (the mission's `customEnvironment`), has no scripts and no specializations, has at least one store item and
  nothing in game.

## When it counts
- **USE-020** Nothing is counted when the map loads (the savegame's vehicles come later); 20 seconds of game time
  after the load the mod counts, writes ModList.txt and ModList.csv again, and logs "Counted what each mod has in
  this savegame: <n> mods add shop items but have nothing in it.".
- **USE-021** On a player's game, opening the window counts again; once counted, every write of the mod list counts
  again first.
- **USE-022** Leaving the map before the 20 seconds are up cancels that count.

## The short text
- **USE-030** The in-game text of a mod is "map" for the map being played; "-" before the first count or when the
  mod has neither store items nor anything in game; "<n> (<m> yours)" when some of it is yours; else the number.
