# Changes since last time (CHG)
On every load the mod compares the active mods and DLC with the list it saved the last time this savegame (or, for a
multiplayer player, this server) was loaded, then saves the new list. The changes show in the Changes tab, the
files, the log and a short message on screen.

## The saved list
- **CHG-010** The list is saved per setup in `modSettings/FS25_ModReveal/lastSeen_<key>.xml` under the game's user
  profile folder (the folder is created). On the server, the host's game and in single player the key is
  `savegame<savegame index>` (`savegame0` when there is none); for a player in multiplayer it is
  `server_<server name>`, or `server_<map id>` when the game gives no server name, or `server_unknown`.
- **CHG-011** In the key, every character other than letters, digits, `_` and `-` becomes `_`, and the key is cut to
  80 characters.
- **CHG-012** After the comparison the file is written again with every active mod and then every DLC, in list
  order, as `modReveal.mod(i)` with `#name`, `#title`, `#version` (empty when there is none), `#hash` and `#author`
  (only when known), `#file` (the file name) and `#dlc="true"` for a DLC.
- **CHG-013** Reading the file takes every `mod(i)` entry in turn (up to 10000); an entry without `#name` is
  skipped; an entry without `#title` has its name as title.
- **CHG-014** Without that file (the first visit) there are no changes; the visit is marked as the first one and the
  file is written.

## Kinds of change
- **CHG-020** An active mod or DLC that isn't in the saved list is NEW.
- **CHG-021** When the version differs from the saved one it is UPDATED, or OLDER when the new version is lower
  (CHG-030); the old version is kept with it.
- **CHG-022** With the same version, it is CHANGED (a new file) when both the saved and the current file hash are
  known and differ; otherwise it hasn't changed.
- **CHG-023** A saved mod that is no longer active is REMOVED; it keeps the saved title, version, author, hash and
  DLC flag, and the saved file name (or, when that is missing, the name for a DLC and `<name>.zip` for a mod).
- **CHG-024** The changes are listed NEW first, then UPDATED, OLDER and CHANGED, each sorted by title; then the
  REMOVED ones, sorted by title.

## Comparing versions
- **CHG-030** Equal version texts are the same version. Otherwise the numbers in them are compared one by one, a
  missing number counting as 0 ("1.10.0.0" is higher than "1.9.0.0", "2" is higher than "1.9.9"); when all numbers
  are equal, the texts are compared as text. A missing version counts as an empty text.

## Texts of a change
- **CHG-040** A change reads "New since last time", "Updated <old> > <new>", "Older version <old> > <new>", "Same
  version, different file" or "No longer used"; "?" stands for a missing version.

## The message on screen
- **CHG-050** On a player's game (not on a dedicated server), when it isn't the first visit and something changed,
  8 seconds of game time after the load an info notification says "Mod Reveal: <updated> updated, <new> new,
  <removed> removed since last time. Left Alt + I shows them."; updated counts UPDATED, OLDER and CHANGED.
- **CHG-051** There is no message on a first visit, without changes, on a dedicated server, or when the map is left
  before the 8 seconds are up.
