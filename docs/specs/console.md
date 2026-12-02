# Console and log (CON)
Four console commands show the list without the window (also on a dedicated server), and the game log gets a
summary of the mod list and the changes on every load.

## Console commands
- **CON-010** When a map loads, the commands `modReveal`, `modRevealExport`, `modRevealChanges` and `modRevealShow`
  are added, each with a description; leaving the map removes all four.
- **CON-011** `modReveal` prints "Active mods (<n>):", one line per mod ("  <title> <version> <author> <file>",
  padded to 45, 14 and 28 characters, "-" for a missing version or author), the same for "Active DLC" and, when
  known, "Installed but not used", and answers "<n> mods, <n> DLC".
- **CON-012** `modRevealExport` writes ModList.txt and ModList.csv and answers "Mod list written to
  <folder>ModList.txt and ModList.csv", or "Could not write the mod list to <folder>".
- **CON-013** `modRevealChanges` answers "First visit here: changes show from the next load on." on a first visit
  and "No mod changes since last time." without changes; otherwise it prints one line per change ("  <kind> <title>
  <change text>") and answers "<n> changes".
- **CON-014** `modRevealShow` opens the window (as source "console") and answers "Mod Reveal window opened (close the
  console with ~ to use it)."; on a dedicated server it opens nothing and answers "Not on a dedicated server: use
  modReveal or modRevealExport.".

## Log
- **CON-020** Every log line of the mod starts with "[ModReveal] ".
- **CON-021** On every load the log says "<n> mods and <n> DLC active (script mods: <n>, maps: <n>), <n> installed
  but not used. Game <version>, <mode>." ("?" for not used when unknown).
- **CON-022** Then one line per mod not for multiplayer ("  not for multiplayer: <title> (<file>)"), unzipped folder
  ("  unzipped folder: <file>") and possible duplicate ("  possible duplicate: <title> (<file>)").
- **CON-023** Then "First visit here: the list is saved, changes show from the next load on.", "No mod changes since
  last time." or "Changed since last time:" followed by one line per change ("  <kind> <title> (<file>) <change
  text>").
