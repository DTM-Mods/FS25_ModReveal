# The window (WIN)
Left Alt + I opens the mod list window, drawn straight onto the screen over the game: tabs for the active mods, the
DLC, the mods not used and the changes, a search, a sort, the list, the details of the selected mod and the keys.
While it is open it has its own keys, works with the mouse and hides the game's HUD.

## Opening and closing
- **WIN-010** The toggle action `MR_TOGGLE` is registered with the player's global actions (on foot and in vehicles,
  see MOD-030), on key press only, and shows in the F1 help box at the lowest priority (`GS_PRIO_VERY_LOW`, when the
  game has it); it opens the window and, while open, closes it. The log says once per context "Key binding MR_TOGGLE
  registered for <context or "on foot">: yes" (or "NO (another action may own the key)" when the game gives no
  event); when the game doesn't know the action, it says once that Left Alt + I still works through the keyboard
  watch.
- **WIN-011** The keyboard watch: pressing I with Left Alt held also opens and closes the window, once per press
  (until I is released), not with Ctrl or Shift held (Ctrl + Left Alt + I is AutoDrive's), and not while a game menu
  or the chat is shown and the window is closed.
- **WIN-012** A second toggle within 250 ms of the last one is ignored, so the key binding and the keyboard watch
  seeing the same press open the window only once.
- **WIN-013** The window doesn't open while a game menu or dialog is shown (the log says "Not opened (<source>):
  <menu> is open."), and closes when one comes up while it is open. Without the game's GUI manager neither check
  fails.
- **WIN-014** While open, the window has its own input context (`MOD_REVEAL`) with only its own actions (Esc, the
  toggle, up / down, left / right, previous / next page, the two menu extra buttons), so the keys don't drive the
  vehicle or the player; they are hidden from the key help, up / down fires every frame while held, and the mouse
  cursor shows. Closing gives back the previous context and hides the cursor.
- **WIN-015** Opening hides the game's HUD when it is shown; closing shows it again only when the window hid it (a
  HUD the player had hidden stays hidden). Without a HUD nothing happens.
- **WIN-016** The window opens on the Changes tab when the change message (CHG-050) hasn't shown yet, or when it is
  opened for the first time since the savegame loaded and there are changes (not on a first visit); otherwise on the tab where
  it was left. The log says once per source "Window opened by <source>.".
- **WIN-017** Esc (`MENU_BACK`) clears the search when there is one, and closes the window otherwise.
- **WIN-018** Leaving the map closes the open window.
- **WIN-019** The window is drawn after the whole mission (the HUD and other mods' overlays included), from the
  `FSBaseMission.draw` hook; the mod listener's draw only draws it when that hook hasn't drawn in the last 2 frames.
  Nothing is drawn while the window is closed.

## Tabs
- **WIN-020** The tabs are "ACTIVE MODS (<n>)", "DLC (<n>)", "NOT USED (<n>)" (only when the installed mods are
  known, LIST-050) and "CHANGES (<n>)"; the selected tab is gold with dark text, the others green with cream text.
- **WIN-021** Left / Right (`MENU_AXIS_LEFT_RIGHT`, past half way) and LB / RB (`MENU_PAGE_PREV` / `MENU_PAGE_NEXT`)
  select the previous / next tab, going round from the last to the first and back; a click on a tab selects it.
  Another tab selects its first row and scrolls to the top.
- **WIN-022** LB / RB and the two menu extra buttons act in the next frame, and not at all when a letter was typed
  in the same frame (their keyboard keys are letters, which go to the search).

## Search
- **WIN-030** Typing adds the character to the search (unicode 32 and up, not 127; as UTF-8 through the game's
  `unicodeToUtf8`, or as itself below 128 when the game has no such function) while the search is shorter than 40
  characters (counted as UTF-8 characters, not bytes, so "ä" counts as one); keys with Alt or Ctrl held don't type;
  Backspace removes the last character (a whole UTF-8 character). Only while the window is open, on key down.
- **WIN-031** The list shows only the mods whose title, mod name, author, file name (as the File column shows it,
  e.g. `FS25_Mod.zip` or `FS25_Mod/`) or version contain the search, case ignored. A new search selects the first row
  and scrolls to the top.
- **WIN-032** The search box shows "Type to search..." when empty, else the search with a "_" cursor that blinks
  every 500 ms; a search too long for the box shows its end.
- **WIN-033** An empty list says "No mod matches the search. Backspace or Esc clears it." when there is a search; on
  the Changes tab, the first-visit text ("First time here: the mod list is saved now. ...") or "No mods changed since
  the last time you played here."; otherwise "Nothing here.".

## Sort
- **WIN-040** The SORT button reads "SORT: <sort>" and steps through NAME, IN GAME, AUTHOR, FILE and LOAD ORDER and
  back to NAME (also with the first menu extra button); it isn't shown on the Changes tab, which keeps the change
  order (CHG-024). A new sort selects the first row and scrolls to the top.
- **WIN-041** NAME keeps the list order (LIST-060); IN GAME puts the least in game first and the mods with neither
  store items nor anything in game, the ones not counted yet and the map being played last; AUTHOR sorts by author,
  case ignored, mods without an author last, after every author (also one that starts with a letter beyond ASCII,
  like "Über"); FILE by file name; LOAD ORDER by the place in the mod manager's list.
  Equal values are sorted by title.
- **WIN-042** A click on "<n> with nothing in game" in the summary line selects the active mods tab sorted by IN
  GAME, first row selected.

## Selection
- **WIN-050** Up / Down (`MENU_AXIS_UP_DOWN`, past half way) moves the selection by one row on press; held, it
  repeats after 350 ms every 45 ms, until released (no event for 150 ms, or the axis back in the middle); the
  selection stops at the first and the last row.
- **WIN-051** The mouse wheel moves the selection by 3 rows; a left click on a row selects it.
- **WIN-052** 17 rows show at a time; the list scrolls to keep the selected row in view, and has a scroll bar when
  not every row fits.

## Header and summary
- **WIN-060** The header says "MOD REVEAL" and, on the right, "<map title>   |   <mode>   |   FS25 <game version>"
  (FILE-021).
- **WIN-061** The summary line says "<n> mods + <n> DLC active   |   Script mods: <n>   |   Maps: <n>   |   Store
  items: <n>"; on the right, when there are any, "<n> not for multiplayer" (red), "<n> unzipped" (orange), "<n>
  possible duplicates" (red) and, once counted, "<n> with nothing in game" (orange).

## The list
- **WIN-070** The columns are #, Mod, Info, In game, Version, Author and File. A row shows its number, the title
  (bold when selected), the tags, the in-game text (USE-030, once counted and only for active mods), the version,
  the author or "-" and the file name.
- **WIN-071** A text too wide for its column is cut and ends with "...".
- **WIN-072** The version reads "<old> > <new>" for UPDATED (green) and OLDER (orange) mods, else the version or "-"
  (straw).
- **WIN-073** The in-game text is bold orange for a mod with nothing in game, cream when something is in game, dim
  otherwise.
- **WIN-074** The tags are, in this order: NOTHING IN GAME (once counted), the change (NEW, UPDATED, OLDER, NEW FILE,
  REMOVED), DLC (not on the DLC tab), MAP, SCRIPT, NO MP (an active mod, not a DLC, not for multiplayer), FOLDER and
  DUPLICATE?; only as many as fit in the Info column.
- **WIN-075** Tag colors: NEW and UPDATED green; OLDER, FOLDER and NOTHING IN GAME orange; NO MP, DUPLICATE? and
  REMOVED red; MAP gold; DLC and NEW FILE straw; SCRIPT sage.

## Details
- **WIN-080** The details panel shows the selected mod: its title in gold, with "(<mod name>)" when that differs;
  "Version: ", "Author: ", "File: " and, when known, "Hash: "; then its kind ("DLC", "Map", "Script files: <n>",
  "Specializations: <n>", "Store items: <n>"), "Multiplayer: yes" / "no" when known, "descVersion <n>" when known,
  "Installed, not used here" for a not used mod and its change text; nothing when the list is empty.
- **WIN-081** An orange line warns with "Needs: <dependencies>", "Unzipped folder: multiplayer only accepts zipped
  mods.", "Another active mod has the same name: maybe the same mod twice?" and "This mod says it doesn't support
  multiplayer." when they apply; the last line is the start of the mod's description.
- **WIN-082** For an active mod the panel says what is in the savegame: "Counting what is in the savegame..." before
  the first count; "The map you are playing on." (green); "In this savegame: vehicles / pallets: <n>, buildings: <n>,
  hand tools: <n>" with the parts that aren't 0, each with "(<n> yours)" when some are yours (green); "Nothing from
  this mod is in this savegame: it could be removed." (orange) for a mod with nothing in game; "Nothing from this mod
  is in this savegame." (dim) for another mod with store items and nothing in game; "Adds no shop items (scripts,
  fill types or settings only)." (dim) for a mod with neither.
- **WIN-083** After that, for a mod with store items: "Shop items (<n>): <names>", with ", ..." when it has more
  items than names (USE-013). A mod that isn't active has no such line; the map being played gets it after "The map
  you are playing on.".

## Keys and saving
- **WIN-090** SAVE LIST (the button or the second menu extra button) writes ModList.txt and ModList.csv and shows
  "Saved: <folder>ModList.txt" (or "Could not write to <folder>") in straw at the bottom right for 6 seconds.
- **WIN-091** The bottom line shows the keys: ESC Close, LEFT / RIGHT Tab, UP / DOWN Select, A-Z Search.
- **WIN-092** A left click on a tab, SORT, SAVE LIST, a row or the "nothing in game" count does what it shows;
  other buttons, clicks elsewhere, clicks while the window is closed and clicks after it opens again but before it
  is drawn again (the places of the last drawing are gone on close) do nothing.
- **WIN-093** On a dedicated server the window reacts to no key.
- **WIN-094** With a controller, the stick, LB / RB, B and the menu extra buttons do the same as the keys. [manual]

## Looks
- **WIN-095** The window is a 1640 x 960 panel (in 1920 x 1080 reference pixels) on a dimmed screen, with a gold
  header, in the DTM colors, readable and inside the screen at the game's resolutions. [manual]
