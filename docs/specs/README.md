# Specs

What Mod Reveal must do, as numbered requirements. The offline tests in `tests/` name the IDs they check;
`spec_coverage.py` lists the requirements no test covers (DTM-Mods/.github, `ci/README.md`, section "Specs"). Run
the tests with `python tests/run_all.py` and the check with `python ../.github/ci/spec_coverage.py --strict` from
the mod's folder; the CI build runs both (`spec-check: strict` in `.github/workflows/build.yml`).

New work starts here: change the spec first, then the code and the tests. A requirement that is dropped is
struck through and stays (`~~**LIST-012**~~ Retired in 1.2.0.0, replaced by LIST-031.`); its number is never used
again.

| File | Area | IDs |
|------|------|-----|
| [package.md](package.md) | modDesc.xml, the texts, the key binding, the game functions the mod hooks, loading | `MOD-` |
| [list.md](list.md) | Collecting the mod list: active mods, DLC, what each mod's modDesc says, zip or folder, duplicates, not used, the summary counts | `LIST-` |
| [changes.md](changes.md) | What changed since the last load of this savegame or server: the saved list, the kinds of change, the message on screen | `CHG-` |
| [usage.md](usage.md) | In game: what each mod has in the savegame, what is yours, mods with nothing in game | `USE-` |
| [files.md](files.md) | The files in `modSettings/FS25_ModReveal/`: ModList.txt, ModList.csv, Changes.txt | `FILE-` |
| [console.md](console.md) | The console commands and the log | `CON-` |
| [window.md](window.md) | The window: opening and closing, tabs, search, sort, the list, details, keys, mouse | `WIN-` |

Tags at the end of a requirement: `[manual]` only checkable in the game (no test needed), `[todo]` planned, not built.

Written in American English, like everything the player reads (color, center, plow; cover crop, not `catch crop`):
the spec check reports British spellings and terms.
