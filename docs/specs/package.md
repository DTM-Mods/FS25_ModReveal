# The mod package (MOD)
What `modDesc.xml` declares: the mod's name and author, its two scripts, its one key binding and the texts in
English and German. The scripts hook two game functions once, and load without an error when those are missing.

## modDesc.xml
- **MOD-010** The mod is "Mod Reveal" by "DTM Mods, Fennell" (descVersion 116), supports multiplayer, has the icon
  `icon_ModReveal.dds`, its texts in `translations/l10n_<language>.xml` and a description in English and German.
- **MOD-011** The scripts load in this order: `scripts/ModRevealDisplay.lua`, `scripts/ModReveal.lua`. They register
  one mod event listener (`ModReveal`, with loadMap, deleteMap, update, draw, mouseEvent and keyEvent).
- **MOD-012** There is one action, `MR_TOGGLE`, named "Mod Reveal: mod list" in the controls ("Mod Reveal: Modliste"
  in German), with the default Left Alt + I on the keyboard (`KEY_lalt KEY_i`) and no default on a controller.

## Texts
- **MOD-020** Every text the scripts use (`mr_*`, including the `mr_sort_<sort>` and `mr_chip_<kind>` texts they
  build) is in `translations/l10n_en.xml`, and every action has its `input_` text there.
- **MOD-021** `l10n_de.xml` has exactly the same text names as `l10n_en.xml`, and each German text has the same
  `%d` / `%s` placeholders in the same order as the English one.

## Game functions the mod hooks
- **MOD-030** After the game's `PlayerInputComponent.registerGlobalPlayerActionEvents` has run (it still runs, with
  its arguments), the mod registers its toggle action (see WIN-010).
- **MOD-031** After the game's `FSBaseMission.draw` has run (it still runs, with its arguments), the window draws
  (see WIN-019).
- **MOD-032** Each of the two hooks is put in only once, even when the scripts are loaded again (another savegame in
  the same session); the hook always calls the window of the scripts loaded last.
- **MOD-033** Without `PlayerInputComponent` or without `FSBaseMission.draw` the scripts load without an error and
  leave the missing part alone.
