# The mod list (LIST)
When a map loads, Mod Reveal reads every active mod and DLC from the game's mod manager, fills in what the mod
manager doesn't say from each active mod's own modDesc.xml, and finds the mods that are installed but not used. Every
field of a mod item is optional.

## Active mods and DLC
- **LIST-010** The active mods and DLC are the items of `g_modManager:getActiveMods()`, read again on every load;
  without a mod manager, without that function, or when it returns no table, both lists are empty and nothing fails.
- **LIST-011** An item is a DLC when its `isDLC` is true or its mod name starts with `pdlc_`; DLC go into the DLC
  list, everything else into the mods list.
- **LIST-012** The mod name, title, version and author come from the item, with runs of whitespace made one space and
  the ends trimmed; an empty value counts as none. A mod without a name is named "?", a mod without a title gets
  its mod name as title.
- **LIST-013** The file hash is the item's `fileHash` when it is a text that isn't empty; the item's
  `isMultiplayerSupported` and `isDirectory` are used when they are true or false; the description is the item's
  `description` with `<...>` tags replaced by spaces and the whitespace collapsed; `hasScripts` true counts as
  one script.
- **LIST-014** Each active mod remembers its place in the mod manager's list (its load order, see WIN-041).

## What each mod's modDesc.xml says
- **LIST-020** For each active mod and DLC the mod reads its modDesc.xml: the item's `modFile` when it ends in
  `modDesc.xml` (case ignored), else `modDesc.xml` in its `modDir`. Without either, when the file doesn't exist or
  can't be loaded, nothing more is read.
- **LIST-021** From modDesc.xml come: the descVersion; multiplayer support (only when the item didn't say; a modDesc
  without `multiplayer#supported="true"` counts as not for multiplayer); the number of `extraSourceFiles` source
  files (at least 1 when the item has scripts); the number of specializations; the number of store items; whether
  it is a map (it has `maps.map`); and the version and author when the item had none.
- **LIST-022** Its dependencies are the texts of `dependencies.dependency`, in order, empty ones skipped, at most 100.
- **LIST-023** Each count stops at 10000.

## Zip or folder
- **LIST-030** When the item doesn't say whether it is a folder, an active mod (not a DLC) is a folder when no
  `<modDir without the trailing slashes>.zip` exists, and a zip when it does; a mod without a usable `modDir` stays
  unknown.
- **LIST-031** When no active mod's zip is found at all, the check is taken as not working on this system: every
  mod it checked stays unknown (no FOLDER tag), none is called a folder.
- **LIST-032** A mod's file name is its mod name for a DLC, `<mod name>/` for a folder and `<mod name>.zip`
  otherwise (also when unknown).

## Duplicates
- **LIST-040** Two or more active mods (not DLC) with the same title, case ignored, are all marked as possible
  duplicates; a DLC never is.

## Not used
- **LIST-050** The installed mods come from `g_modManager:getMods()` when it returns a list that isn't empty, else
  from `g_modManager.mods` when that is a list that isn't empty; otherwise the game doesn't tell and the mod treats
  "not used" as unknown (see WIN-020).
- **LIST-051** "Not used" are the installed items that are tables with a mod name that no active mod or DLC has.
  They are not active and keep only what their item says (their modDesc.xml is not read). When the item doesn't say
  whether it is a folder, a not used mod (not a DLC) gets the zip check of LIST-030, but only when that check found
  an active mod's zip (LIST-031); otherwise it stays unknown. Its file name is made the same way (LIST-032), so an
  unzipped one shows as `<mod name>/`.

## Order
- **LIST-060** The mods, the DLC and the not used mods are each sorted by title, case ignored (with the game's
  `utf8ToLower` when it has it), then by mod name.

## Summary counts
- **LIST-070** The summary counts the active mods and DLC, and among the active mods (not DLC) the maps, the script
  mods (at least one script), the mods not for multiplayer, the folders, the possible duplicates, the store items of
  their modDesc.xml added up, and the mods with nothing in game (see USE-014); and the number of not used mods, or
  none when unknown.
- **LIST-071** It also counts the changes (see CHG): new, removed, and updated, which includes older versions and
  same-version new files.
