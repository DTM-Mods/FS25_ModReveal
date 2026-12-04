"""ModList.txt, ModList.csv and Changes.txt (docs/specs/files.md)."""
from harness import OUT, Game, check, mod_files, test

FILES = {**mod_files("FS25_A", multiplayer=True, scripts=2, store=1),
         **mod_files("FS25_Map", multiplayer=False, is_map=True),
         **mod_files("FS25_Folder", zipped=False, multiplayer=True),
         **mod_files("FS25_D1", multiplayer=True), **mod_files("FS25_D2", multiplayer=True),
         **mod_files("FS25_Idle", multiplayer=True, store=2),
         **mod_files("pdlc_dlc", multiplayer=False),
         "/mods/FS25_Gone.zip": "<zip>", "/mods/FS25_New.zip": "<zip>", "/mods/FS25_U.zip": "<zip>"}
FIRST = r"""T.active = {
    T_mod("FS25_A", {title = "Alpha", version = "1.2.0.0", author = "Alice", fileHash = "ha"}),
    T_mod("FS25_Map", {title = "Big Map", version = "2.0", author = "Bob"}),
    T_mod("FS25_Folder", {title = "Folder Mod", version = "0.1", author = "Carl"}),
    T_mod("FS25_D1", {title = "Twin", version = "1.0", author = "Dan"}),
    T_mod("FS25_D2", {title = "twin", version = "1.0", author = "Dan"}),
    T_mod("FS25_Idle", {title = "Idle Shop", version = "1.0", author = "Eve"}),
    T_mod("FS25_Gone", {title = "Gone Soon", version = "4.0", author = "Gil"}),
    T_mod("pdlc_dlc", {title = "Some DLC", version = "1.0", author = "GIANTS"})}
T.all = {T.active[1], T_mod("FS25_U", {title = "Unused Mod", version = "9", author = "Uma", isMultiplayerSupported = false})}
g_storeManager.items = {{customEnvironment = "FS25_A", name = "Tractor"}, {customEnvironment = "FS25_Idle", name = "Silo"},
    {customEnvironment = "FS25_Idle", name = "Shed"}}
g_currentMission.vehicleSystem.vehicles = {T_obj("FS25_A", 1), T_obj("FS25_A", 2), T_obj("FS25_A", 1)}
"""
SECOND = r"""T.active = {
    T_mod("FS25_A", {title = "Alpha", version = "1.3.0.0", author = "Alice", fileHash = "hb"}),
    T_mod("FS25_Map", {title = "Big Map", version = "1.9", author = "Bob"}),
    T_mod("FS25_Folder", {title = "Folder Mod", version = "0.1", author = "Carl"}),
    T_mod("FS25_D1", {title = "Twin", version = "1.0", author = "Dan"}),
    T_mod("FS25_D2", {title = "twin", version = "1.0", author = "Dan"}),
    T_mod("FS25_Idle", {title = "Idle Shop", version = "1.0", author = "Eve"}),
    T_mod("FS25_New", {title = "Brand New", version = "1.0", author = "Nat"}),
    T_mod("pdlc_dlc", {title = "Some DLC", version = "1.0", author = "GIANTS"})}
"""


def second_load(setup=""):
    g = Game(setup=FIRST + setup, files=FILES)
    g.reload(SECOND)
    return g


@test
def written_on_every_load():
    g = Game(setup=FIRST, files=FILES)
    check(g.text("ModList.txt") and g.text("ModList.csv"), "FILE-010 ModList.txt and ModList.csv written at load")
    check(OUT in g.vfs, "FILE-010 the folder is created")
    check("Changed since last time" not in g.text("ModList.txt"), "first visit")
    g.reload(SECOND)
    check("== Changed since last time (4) ==" in g.text("ModList.txt"), "FILE-010 written after the change check")
    check(g.writes.count(OUT + "ModList.txt") == 2, "FILE-010 written again on the next load")
    g.run('T_console("modRevealExport")')
    check(g.writes.count(OUT + "ModList.csv") == 3, "FILE-010 CON-012 written by modRevealExport")
    g = Game(setup=FIRST + "g_dedicatedServer = {}", files=FILES)
    check(g.text("ModList.txt") and g.text("ModList.csv"), "FILE-010 on a dedicated server too")
    check("Dedicated server" in g.lines("ModList.txt")[2], "FILE-021 the dedicated server's mode")


@test
def only_in_its_own_folder():
    g = second_load()
    g.run(r"""for i = 1, 250 do T_frame(100) end
        T_console("modRevealShow"); T_draw(); T_click("SAVE LIST"); T_console("modRevealExport"); T_press("MENU_BACK")""")
    names = set()
    for path in g.writes:
        check(path.startswith(OUT), "FILE-011 written outside modSettings/FS25_ModReveal: " + path)
        names.add(path[len(OUT):])
    check(names == {"ModList.txt", "ModList.csv", "Changes.txt", "lastSeen_savegame3.xml"}, "FILE-011 files: %s" % sorted(names))


@test
def failures_are_logged():
    g = Game(setup=FIRST, files=FILES, load_map=False)
    g.fail |= {OUT + "ModList.txt", OUT + "Changes.txt", OUT + "lastSeen_savegame3.xml"}
    g.run(r"""T_listener():loadMap("map.i3d")
    ok(T_logHas("[ModReveal] Could not write the mod list to /profile/modSettings/FS25_ModReveal/"), "FILE-012 mod list")
    ok(T_logHas("[ModReveal] Could not write /profile/modSettings/FS25_ModReveal/Changes.txt"), "FILE-012 Changes.txt")
    ok(T_logHas("[ModReveal] Could not write /profile/modSettings/FS25_ModReveal/lastSeen_savegame3.xml"), "FILE-012 saved list")
    ok(T_logStarting("[ModReveal] 7 mods and 1 DLC active") ~= nil, "FILE-012 goes on: the summary is logged")
    ok(T.consoleCmds.modReveal ~= nil, "FILE-012 goes on: the console commands are there")
    local okWrite, dir = ModReveal.export()
    eq(okWrite, false, "FILE-012 the write failed"); eq(dir, "/profile/modSettings/FS25_ModReveal/", "FILE-012 the folder")
    """)
    check(g.text("ModList.csv") is not None, "FILE-012 the other file is still written")
    g = Game(setup=FIRST, files=FILES, load_map=False)
    g.fail.add(OUT + "ModList.csv")
    g.run(r"""T_listener():loadMap("map.i3d")
    ok(T_logHas("[ModReveal] Could not write the mod list to /profile/modSettings/FS25_ModReveal/"), "FILE-012 the csv failing too")""")


@test
def crlf_line_ends():
    g = second_load()
    for name in ("ModList.txt", "ModList.csv", "Changes.txt"):
        content = g.text(name)
        check(content.count("\n") > 5 and content.count("\n") == content.count("\r\n"), "FILE-013 CR LF in " + name)
    check(g.text("Changes.txt").endswith("\r\n"), "FILE-040 Changes.txt ends with a line break")
    check(g.text("ModList.txt").endswith("\r\n") and not g.text("ModList.txt").endswith("\r\n\r\n"),
          "FILE-013 ModList.txt ends with one CR LF")
    check(g.text("Changes.txt").endswith("\r\n") and not g.text("Changes.txt").endswith("\r\n\r\n"),
          "FILE-013 Changes.txt ends with one CR LF")
    check(g.text("ModList.csv").endswith("\r\n") and not g.text("ModList.csv").endswith("\r\n\r\n")
          and g.text("ModList.csv").split("\r\n")[-2].startswith("removed,"),
          "FILE-013 ModList.csv's last row ends with one CR LF")


@test
def text_header():
    g = Game(setup=FIRST, files=FILES)
    lines = g.lines("ModList.txt")
    check(lines[0] == "Mod Reveal - mod list", "FILE-020 first line: %r" % lines[0])
    check(lines[1] == "Written: 2026-12-02 10:30", "FILE-020 date: %r" % lines[1])
    check(lines[2] == "Game: Farming Simulator 25 1.5.0.1 | Single player | Map: Riverbend Springs", "FILE-020 game: %r" % lines[2])
    check(lines[3] == "Active: 7 mods, 1 DLC | script mods: 1 | maps: 1 | store items: 3", "FILE-020 active: %r" % lines[3])
    g = Game(setup=FIRST + "getDate = nil; g_gameVersionDisplay = nil; g_currentMission.missionInfo.mapTitle = nil", files=FILES)
    lines = g.lines("ModList.txt")
    check(lines[1] == "Written: ", "FILE-020 no date: %r" % lines[1])
    check(lines[2] == "Game: Farming Simulator 25 1.5.0.1-raw | Single player | Map: ?", "FILE-021 version and ? map: %r" % lines[2])


@test
def game_version_map_and_mode():
    g = Game()
    g.run(r"""
    eq(ModReveal.getGameVersion(), "1.5.0.1", "FILE-021 the display version")
    g_gameVersionDisplay = " "; eq(ModReveal.getGameVersion(), "1.5.0.1-raw", "FILE-021 else the version")
    g_gameVersion = nil; eq(ModReveal.getGameVersion(), "?", "FILE-021 else ?")
    eq(ModReveal.getMapTitle(), "Riverbend Springs", "FILE-021 the map title")
    g_currentMission.missionInfo = nil; eq(ModReveal.getMapTitle(), "?", "FILE-021 no mission info: ?")
    eq(ModReveal.getModeText(), "Single player", "FILE-021 single player")
    g_currentMission.missionDynamicInfo.isMultiplayer = true
    eq(ModReveal.getModeText(), "Multiplayer host", "FILE-021 host")
    g_server = nil; eq(ModReveal.getModeText(), "Multiplayer", "FILE-021 a player in multiplayer")
    g_dedicatedServer = {}; eq(ModReveal.getModeText(), "Dedicated server", "FILE-021 dedicated server")
    g_currentMission = nil; g_dedicatedServer = nil; eq(ModReveal.getModeText(), "Single player", "FILE-021 no mission")
    """)


@test
def watch_out_line():
    g = Game(setup=FIRST, files=FILES)
    check(g.lines("ModList.txt")[4] == "Watch out: 1 not for multiplayer | 1 unzipped folders | 2 possible duplicates",
          "FILE-022 watch out: %r" % g.lines("ModList.txt")[4])
    g = Game(setup='T.active = {T_mod("FS25_A", {title = "Same"}), T_mod("FS25_B", {title = "Same"})}',
             files={**mod_files("FS25_A", multiplayer=True), **mod_files("FS25_B", multiplayer=True)})
    check(g.lines("ModList.txt")[4] == "Watch out: 0 not for multiplayer | 0 unzipped folders | 2 possible duplicates",
          "FILE-022 duplicates alone: %r" % g.lines("ModList.txt")[4])
    g = Game(setup='T.active = {T_mod("FS25_A"), T_mod("FS25_B")}',
             files={**mod_files("FS25_A", multiplayer=True), **mod_files("FS25_B", multiplayer=False)})
    check(g.lines("ModList.txt")[4] == "Watch out: 1 not for multiplayer | 0 unzipped folders | 0 possible duplicates",
          "FILE-022 not for multiplayer alone: %r" % g.lines("ModList.txt")[4])
    g = Game(setup='T.active = {T_mod("FS25_A")}', files=mod_files("FS25_A", multiplayer=True))
    check(not any(l.startswith("Watch out") for l in g.lines("ModList.txt")), "FILE-022 no watch out line when all is well")
    check(g.lines("ModList.txt")[4] == "", "FILE-022 the empty line follows the header")


@test
def counted_lines():
    g = Game(setup=FIRST, files=FILES)
    check(not any(l.startswith("In game =") or l.startswith("Nothing in game") for l in g.lines("ModList.txt")),
          "FILE-023 not before counting")
    g.run("for i = 1, 200 do T_frame(100) end")
    lines = g.lines("ModList.txt")
    check(lines[5] == "In game = vehicles, pallets, buildings and hand tools from that mod in this savegame (and how many are yours).",
          "FILE-023 in game line: %r" % lines[5])
    check(lines[6] == "Nothing in game: 1 mods only add shop items and none of them is in this savegame (candidates to remove).",
          "FILE-023 nothing in game line: %r" % lines[6])
    g = Game(setup=FIRST + "g_dedicatedServer = {}", files=FILES)
    g.run("for i = 1, 200 do T_frame(100) end")
    check(g.lines("ModList.txt")[5] == "In game = vehicles, pallets, buildings and hand tools from that mod in this savegame.",
          "FILE-023 a dedicated server: no yours: %r" % g.lines("ModList.txt")[5])
    g = Game(setup=FIRST + "g_currentMission.playerFarmId = 0", files=FILES)
    g.run("for i = 1, 200 do T_frame(100) end")
    check(g.lines("ModList.txt")[5] == "In game = vehicles, pallets, buildings and hand tools from that mod in this savegame.",
          "FILE-023 USE-012 the spectator farm: no yours: %r" % g.lines("ModList.txt")[5])


@test
def tables_and_their_order():
    g = Game(setup=FIRST, files=FILES)
    lines = g.lines("ModList.txt")
    heads = [l for l in lines if l.startswith("== ")]
    check(heads == ["== Active mods (7) ==", "== Active DLC (1) ==", "== Installed but not used here (1) =="],
          "FILE-024 first visit: no changes table: %s" % heads)
    for head in heads:
        i = lines.index(head)
        rows = {"== Active mods (7) ==": 7, "== Active DLC (1) ==": 1, "== Installed but not used here (1) ==": 1}[head]
        check(lines[i + rows + 2] == "", "FILE-024 an empty line after " + head)
    g.reload(SECOND + "T.all = nil")
    lines = g.lines("ModList.txt")
    heads = [l for l in lines if l.startswith("== ")]
    check(heads == ["== Changed since last time (4) ==", "== Active mods (7) ==", "== Active DLC (1) =="],
          "FILE-024 with changes, without not used: %s" % heads)
    g = Game(setup='T.active = {T_mod("FS25_A")}; T.all = {T.active[1]}')
    lines = g.lines("ModList.txt")
    i = lines.index("== Active DLC (0) ==")
    check(lines[i + 1] == "(none)" and lines[i + 2] == "", "FILE-024 an empty table says (none)")


@test
def columns():
    long_title = "L" * 70
    g = Game(setup=r"""T.active = {T_mod("FS25_A", {title = "Alpha", version = "1.2.0.0", author = "Alice"}),
        T_mod("FS25_B", {title = "\195\132\195\132\195\132\195\132\195\132\195\132\195\132\195\132\195\132\195\132\195\132\195\132",
                         version = NONE, author = NONE})}""")
    lines = g.lines("ModList.txt")
    i = lines.index("== Active mods (2) ==")
    title_w = 12 + 1
    check(lines[i + 1] == "Mod".ljust(title_w) + "Version " + "Author " + "File".ljust(11) + "Notes",
          "FILE-025 header row, columns as wide as their longest value plus one: %r" % lines[i + 1])
    check(lines[i + 2] == "Alpha".ljust(title_w) + "1.2.0.0 " + "Alice  " + "FS25_A.zip ",
          "FILE-025 a row: %r" % lines[i + 2])
    check(lines[i + 3] == "Ä" * 12 + " " + "-".ljust(8) + "-".ljust(7) + "FS25_B.zip ",
          "FILE-025 characters counted with utf8Strlen, - for no version or author: %r" % lines[i + 3])
    g = Game(setup='T.active = {T_mod("FS25_A", {title = "%s", version = "1", author = "A"}), T_mod("FS25_B", {title = "B", version = "1", author = "A"})}' % long_title)
    lines = g.lines("ModList.txt")
    i = lines.index("== Active mods (2) ==")
    check(lines[i + 1].startswith("Mod".ljust(61) + "Version"), "FILE-025 at most 60 wide: %r" % lines[i + 1])
    check(lines[i + 2].startswith("B".ljust(61) + "1".ljust(8)), "FILE-025 short value padded to 61: %r" % lines[i + 2])
    check(lines[i + 3].startswith(long_title + " 1".ljust(9)), "FILE-025 a longer value is followed by one space: %r" % lines[i + 3])
    g = Game(setup='utf8Strlen = nil\nT.active = {T_mod("FS25_A", {title = "Alpha", version = "1", author = "A"})}')
    lines = g.lines("ModList.txt")
    check(lines[lines.index("== Active mods (1) ==") + 2].startswith("Alpha".ljust(11) + "1".ljust(8)), "FILE-025 without utf8Strlen")


@test
def notes():
    g = Game(setup=FIRST, files=FILES)
    def notes_of(start):
        line = next(l for l in g.lines("ModList.txt") if l.startswith(start))
        return line[line.index(".zip ") + 5:].strip() if ".zip " in line else line.rsplit("  ", 1)[-1].strip()
    check(notes_of("Alpha") == "Script, 1 store items", "FILE-026 kind: %r" % notes_of("Alpha"))
    check(notes_of("Big Map") == "Map | NOT FOR MULTIPLAYER", "FILE-026 map, not for multiplayer: %r" % notes_of("Big Map"))
    check(g.lines("ModList.txt")[[l.startswith("Folder Mod") for l in g.lines("ModList.txt")].index(True)].endswith("FS25_Folder/  FOLDER (not zipped)"),
          "FILE-026 folder")
    check(notes_of("Twin") == "POSSIBLE DUPLICATE", "FILE-026 duplicate: %r" % notes_of("Twin"))
    dlc = next(l for l in g.lines("ModList.txt") if l.startswith("Some DLC"))
    check(dlc.endswith("pdlc_dlc DLC"), "FILE-026 DLC kind, never NOT FOR MULTIPLAYER: %r" % dlc)
    unused = next(l for l in g.lines("ModList.txt") if l.startswith("Unused Mod"))
    check(unused.endswith("FS25_U.zip "), "FILE-026 a not used mod: no NOT FOR MULTIPLAYER: %r" % unused)
    g.run("for i = 1, 200 do T_frame(100) end")
    check(notes_of("Alpha") == "Script, 1 store items | In game: 3 (2 yours)", "FILE-026 in game: %r" % notes_of("Alpha"))
    check(notes_of("Idle Shop") == "2 store items | NOTHING IN GAME", "FILE-026 nothing in game: %r" % notes_of("Idle Shop"))
    check(notes_of("Big Map") == "Map | NOT FOR MULTIPLAYER", "FILE-026 - is left out: %r" % notes_of("Big Map"))
    # a not used mod never gets in-game notes
    g.run(r"""local u = ModReveal.unused[1]; u.usage = {storeItems = 1, vehicles = 2, placeables = 0, handTools = 0}; u.inGame = 2
        ok(not ModReveal.buildText():find("In game: 2"), "FILE-026 in-game notes only for active mods")""")
    g = second_load()
    lines = g.lines("ModList.txt")
    i = lines.index("== Changed since last time (4) ==")
    check(lines[i + 1].endswith("Change"), "FILE-025 the changes table's last column: %r" % lines[i + 1])
    check(lines[i + 2].startswith("Brand New") and lines[i + 2].endswith(" New since last time"), "FILE-026 change note: %r" % lines[i + 2])
    check(lines[i + 3].endswith(" Updated 1.2.0.0 > 1.3.0.0"), "FILE-026 change note: %r" % lines[i + 3])
    check(lines[i + 5].startswith("Gone Soon") and lines[i + 5].endswith(" No longer used"), "FILE-026 removed: %r" % lines[i + 5])
    alpha = next(l for l in lines[i + 6:] if l.startswith("Alpha"))
    check(alpha.endswith("Script, 1 store items | Updated 1.2.0.0 > 1.3.0.0"), "FILE-026 the change text in the notes: %r" % alpha)


def csv_rows(g):
    import csv
    import io
    return list(csv.reader(io.StringIO(g.text("ModList.csv"), newline="")))


@test
def csv_rows_and_columns():
    g = Game(setup=FIRST, files=FILES)
    g.reload(SECOND + "T.all = {T.active[1], T_mod('FS25_U', {title = 'Unused Mod', version = '9', author = 'Uma', isMultiplayerSupported = false})}")
    rows = csv_rows(g)
    check(rows[0] == ["status", "mod name", "title", "version", "author", "file", "type", "multiplayer", "hash", "change",
                      "shop items", "in game", "yours", "nothing in game"], "FILE-030 header: %s" % rows[0])
    check([(r[0], r[1]) for r in rows[1:]] == [("active", "FS25_A"), ("active", "FS25_Map"), ("active", "FS25_New"),
                                              ("active", "FS25_Folder"), ("active", "FS25_Idle"), ("active", "FS25_D1"),
                                              ("active", "FS25_D2"), ("active", "pdlc_dlc"), ("not used", "FS25_U"),
                                              ("removed", "FS25_Gone")],
          "FILE-030 active mods, DLC, not used, removed: %s" % [(r[0], r[1]) for r in rows[1:]])
    a = rows[1]
    check(a[2:10] == ["Alpha", "1.3.0.0", "Alice", "FS25_A.zip", "Script, 1 store items", "yes", "hb", "UPDATED"], "FILE-031 a row: %s" % a)
    check(rows[2][7] == "no" and rows[2][9] == "OLDER", "FILE-031 multiplayer no, OLDER: %s" % rows[2])
    check(rows[3][7] == "" and rows[3][9] == "NEW", "FILE-031 multiplayer unknown, NEW: %s" % rows[3])
    check(rows[4][9] == "" and rows[4][5] == "FS25_Folder/", "FILE-031 no change: %s" % rows[4])
    check(rows[8][6] == "DLC", "FILE-031 the DLC's type: %s" % rows[8])
    check(rows[9][7] == "no", "FILE-031 not used, multiplayer from the item: %s" % rows[9])
    check(rows[10][9] == "REMOVED" and rows[10][3] == "4.0", "FILE-031 removed: %s" % rows[10])
    check(all(r[10:] == ["", "", "", ""] for r in rows[1:]), "FILE-032 empty until counted")
    g.run("for i = 1, 200 do T_frame(100) end")
    rows = csv_rows(g)
    check(rows[1][10:] == ["1", "3", "2", "no"], "FILE-032 counted: %s" % rows[1])
    check(rows[5][10:] == ["2", "0", "0", "yes"], "FILE-032 nothing in game: %s" % rows[5])
    check(rows[9][10:] == ["", "", "", ""] and rows[10][10:] == ["", "", "", ""], "FILE-032 not used and removed: not counted")
    g = Game(setup=FIRST + "g_dedicatedServer = {}", files=FILES)
    g.run("for i = 1, 200 do T_frame(100) end")
    rows = csv_rows(g)
    check(rows[1][10:] == ["1", "3", "", "no"], "FILE-032 yours empty on a dedicated server: %s" % rows[1])
    g = Game(setup=FIRST + "g_currentMission.playerFarmId = 0", files=FILES)
    g.run("for i = 1, 200 do T_frame(100) end")
    rows = csv_rows(g)
    check(rows[1][10:] == ["1", "3", "", "no"], "FILE-032 USE-012 yours empty for the spectator farm: %s" % rows[1])


@test
def csv_quoting():
    g = Game(setup=r"""T.active = {T_mod("FS25_Q", {title = 'Say "hi", ok', author = "A;B", fileHash = "x\ny", version = "1"})}""")
    content = g.text("ModList.csv")
    check('"Say ""hi"", ok"' in content, "FILE-033 comma and quotes: %r" % content)
    check(',"A;B",' in content, "FILE-033 a semicolon")
    check('"x\ny"' in content, "FILE-033 a line break")
    check(',"Say ""hi"", ok",1,"A;B",FS25_Q.zip,' in content, "FILE-033 plain values without quotes: %r" % content)


@test
def changes_file():
    g = Game(setup=FIRST, files=FILES)
    lines = g.lines("Changes.txt")
    check(lines == ["modRevealChanges\t1", "load\t2026-12-02 10:30", "setup\tsavegame3", "map\tRiverbend Springs",
                    "game\t1.5.0.1", "mods\t7\t1", "firstVisit\tyes", ""], "FILE-040 first visit: %s" % lines)
    g.run('T.date = "2026-12-02 11:45"')
    g.reload(SECOND)
    lines = g.lines("Changes.txt")
    check(lines[:7] == ["modRevealChanges\t1", "load\t2026-12-02 11:45", "setup\tsavegame3", "map\tRiverbend Springs",
                        "game\t1.5.0.1", "mods\t7\t1", "firstVisit\tno"], "FILE-040 header: %s" % lines[:7])
    check(lines[7:] == ["change\tNEW\tBrand New\tFS25_New.zip\t\t1.0\tmod",
                        "change\tUPDATED\tAlpha\tFS25_A.zip\t1.2.0.0\t1.3.0.0\tmod",
                        "change\tOLDER\tBig Map\tFS25_Map.zip\t2.0\t1.9\tmod",
                        "change\tREMOVED\tGone Soon\tFS25_Gone.zip\t4.0\t\tmod", ""],
          "FILE-040 FILE-041 change lines: %s" % lines[7:])
    g.run('T.date = "2026-12-02 12:00"; for i = 1, 300 do T_frame(100) end; T_console("modRevealExport")')
    check(g.writes.count(OUT + "Changes.txt") == 2, "FILE-040 written once per load")
    check(g.lines("Changes.txt")[1] == "load\t2026-12-02 11:45", "FILE-040 the load's time")


@test
def changes_file_values():
    saved = ('<modReveal><mod name="FS25_C" title="Charlie" version="1.0" hash="h1"/>'
             '<mod name="pdlc_r" title="Tab\tbed" version="2.0" dlc="true"/></modReveal>')
    g = Game(setup='getDate = nil; T.active = {T_mod("FS25_C", {title = "Charlie", version = "1.0", fileHash = "h2"})}',
             files={OUT + "lastSeen_savegame3.xml": saved})
    lines = g.lines("Changes.txt")
    check(lines[1] == "load\tunknown", "FILE-040 no date: unknown")
    check("change\tCHANGED\tCharlie\tFS25_C.zip\t1.0\t1.0\tmod" in lines, "FILE-041 CHANGED: old and new are the version: %s" % lines)
    check("change\tREMOVED\tTab bed\tpdlc_r\t2.0\t\tdlc" in lines, "FILE-041 a tab becomes a space, a DLC: %s" % lines)
    g.run(r"""ModReveal.changes = {{change = "NEW", title = "Line\nbreak", fileName = "a\r\nb", version = "1", isDLC = false}}
        ModReveal.writeChangesFile()""")
    check(g.lines("Changes.txt")[7] == "change\tNEW\tLine break\ta  b\t\t1\tmod", "FILE-041 line breaks become spaces: %r" % g.lines("Changes.txt")[7])
