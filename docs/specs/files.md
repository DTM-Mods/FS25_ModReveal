# Files (FILE)
The mod writes the mod list to `modSettings/FS25_ModReveal/` in the game's user profile folder, on players' games
and on a dedicated server: ModList.txt to read or paste into Discord, ModList.csv for a spreadsheet, and
Changes.txt with the changes of the last load for server scripts.

## When and where
- **FILE-010** On every load of a map, after the change check, ModList.txt and ModList.csv are written (the folder is
  created), on a dedicated server too; they are written again 20 seconds later (USE-020), by SAVE LIST (WIN-090) and
  by `modRevealExport` (CON-012).
- **FILE-011** The mod writes files only in that folder: ModList.txt, ModList.csv, Changes.txt and the saved lists
  (CHG-010).
- **FILE-012** When a file can't be created, the mod logs "Could not write the mod list to <folder>" (the mod list),
  "Could not write <folder>Changes.txt" or "Could not write <path>" (the saved list), and goes on.
- **FILE-013** Lines in all three files are separated by CR LF, and each file ends with one (ModList.txt's last
  line is the empty line of FILE-024; Changes.txt see FILE-040; ModList.csv's last row ends with one too).

## ModList.txt
- **FILE-020** The text starts with "Mod Reveal - mod list", "Written: <date and time>" (`YYYY-MM-DD HH:MM`, empty
  when the game gives no date), "Game: Farming Simulator 25 <game version> | <mode> | Map: <map title>" and "Active:
  <n> mods, <n> DLC | script mods: <n> | maps: <n> | store items: <n>".
- **FILE-021** The game version is the game's display version, else its version, else "?"; the map title is the
  mission's map title or "?"; the mode is "Dedicated server", "Multiplayer host", "Multiplayer" (a player in
  multiplayer) or "Single player".
- **FILE-022** When there are mods not for multiplayer, folders or possible duplicates, the next line is "Watch out:
  <n> not for multiplayer | <n> unzipped folders | <n> possible duplicates".
- **FILE-023** Once counted (USE-020) two lines follow: "In game = vehicles, pallets, buildings and hand tools from
  that mod in this savegame." (with " (and how many are yours)" before the period on a player's game, not for the
  spectator farm, see USE-012) and "Nothing in game: <n> mods only add shop items and none of them is in this
  savegame (candidates to remove)."
- **FILE-024** Then the tables "Changed since last time" (not on a first visit), "Active mods", "Active DLC" and
  "Installed but not used here" (only when known), each headed "== <name> (<count>) ==" and followed by an empty
  line; an empty table says "(none)".
- **FILE-025** A table has the columns Mod, Version, Author, File and Notes (Change in the changes table), each as
  wide as its longest value (at least 10, 7, 6 and 4 characters for Mod, Version, Author and File, at most 60,
  counted with the game's `utf8Strlen` when it has it) plus one space; a longer value is followed by one space; a
  missing version or author shows "-".
- **FILE-026** The notes of a mod are, joined with " | ": its kind ("DLC", "Map", "Script", "<n> store items",
  joined with ", "), "NOT FOR MULTIPLAYER" (an active mod, not a DLC), "FOLDER (not zipped)", "POSSIBLE DUPLICATE",
  its change text (CHG-040), and once counted, for an active mod, "NOTHING IN GAME" or "In game: <in-game text>"
  (USE-030) unless that text is "-". In the changes table the note is the change text.

## ModList.csv
- **FILE-030** The first line is `status,mod name,title,version,author,file,type,multiplayer,hash,change,shop
  items,in game,yours,nothing in game`; then one line per active mod ("active"), DLC ("active"), not used mod ("not
  used") and removed mod ("removed"), in that order.
- **FILE-031** The type is the kind text (FILE-026), multiplayer is "yes", "no" or empty when unknown, change is the
  change kind (NEW, UPDATED, OLDER, CHANGED, REMOVED) or empty.
- **FILE-032** Shop items, in game and nothing in game ("yes" / "no") are empty until counted and for mods that
  weren't counted (not used, removed); yours is empty on a dedicated server and for the spectator farm too.
- **FILE-033** A value with a comma, a quote, a line break or a semicolon is put in quotes, with quotes in it
  doubled.

## Changes.txt
- **FILE-040** Written once on every load of a map, after the change check, as tab separated lines:
  `modRevealChanges 1`, `load <date and time of the load>` ("unknown" when the game gives no date), `setup <key>`
  (CHG-010), `map <map title>`, `game <game version>`, `mods <mods> <DLC>`, `firstVisit yes|no`, then one line per
  change in the change order (CHG-024): `change <kind> <title> <file> <old version> <new version> mod|dlc`; the file
  ends with a line break.
- **FILE-041** The old version is empty for NEW and is the saved version for UPDATED and OLDER, else the version;
  the new version is empty for REMOVED. Tabs and line breaks inside a value become spaces.
