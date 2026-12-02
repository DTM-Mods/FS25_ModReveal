"""The console commands and the log (docs/specs/console.md)."""
from harness import OUT, Game, check, test
from test_files import FILES, FIRST, SECOND

NAMES = ("modReveal", "modRevealExport", "modRevealChanges", "modRevealShow")


def log(g):
    return list(g.ev("T.log").values())


def row(title, version, author, file):
    return "  %s %s %s %s" % (title.ljust(45), version.ljust(14), author.ljust(28), file)


@test
def commands_added_and_removed():
    g = Game(load_map=False)
    check(g.ev("next(T.consoleCmds)") is None, "CON-010 no commands before the map loads")
    g.run('T_listener():loadMap("map.i3d")')
    for name in NAMES:
        check(g.ev("T.consoleCmds.%s ~= nil and T.consoleCmds.%s.target == ModReveal" % (name, name)), "CON-010 %s added" % name)
        check(len(g.ev("T.consoleCmds.%s.description" % name) or "") > 10, "CON-010 %s has a description" % name)
    check(g.ev("T.consoleCmds.modRevealShow.description") == "Opens the Mod Reveal window (same as Left Alt + I)", "CON-010 description")
    g.run("T_listener():deleteMap()")
    check(g.ev("next(T.consoleCmds)") is None, "CON-010 all four removed when the map is left")


@test
def list_command():
    g = Game(setup=FIRST, files=FILES)
    g.run("T.log = {}")
    answer = g.ev('T_console("modReveal")')
    check(answer == "7 mods, 1 DLC", "CON-011 answer: %r" % answer)
    lines = log(g)
    check(lines[0] == "Active mods (7):", "CON-011 heading: %r" % lines[0])
    check(lines[1] == row("Alpha", "1.2.0.0", "Alice", "FS25_A.zip"), "CON-011 a mod line: %r" % lines[1])
    check(lines[8] == "Active DLC (1):" and lines[9] == row("Some DLC", "1.0", "GIANTS", "pdlc_dlc"), "CON-011 DLC: %s" % lines[8:10])
    check(lines[10] == "Installed but not used (1):" and lines[11] == row("Unused Mod", "9", "Uma", "FS25_U.zip"),
          "CON-011 not used: %s" % lines[10:])
    check(len(lines) == 12, "CON-011 nothing else: %d lines" % len(lines))
    g = Game(setup='T.active = {T_mod("FS25_X", {version = NONE, author = NONE})}')
    g.run("T.log = {}")
    g.ev('T_console("modReveal")')
    lines = log(g)
    check(lines == ["Active mods (1):", row("FS25_X", "-", "-", "FS25_X.zip"), "Active DLC (0):"],
          "CON-011 - for missing values, no not used list when unknown: %s" % lines)


@test
def export_command():
    g = Game()
    answer = g.ev('T_console("modRevealExport")')
    check(answer == "Mod list written to %sModList.txt and ModList.csv" % OUT, "CON-012 answer: %r" % answer)
    g.fail.add(OUT + "ModList.txt")
    answer = g.ev('T_console("modRevealExport")')
    check(answer == "Could not write the mod list to " + OUT, "CON-012 failure: %r" % answer)


@test
def changes_command():
    g = Game(setup=FIRST, files=FILES)
    check(g.ev('T_console("modRevealChanges")') == "First visit here: changes show from the next load on.", "CON-013 first visit")
    g.reload()
    check(g.ev('T_console("modRevealChanges")') == "No mod changes since last time.", "CON-013 no changes")
    g.reload(SECOND)
    g.run("T.log = {}")
    answer = g.ev('T_console("modRevealChanges")')
    check(answer == "4 changes", "CON-013 answer: %r" % answer)
    lines = log(g)
    check(lines[0] == "  %s %s %s" % ("NEW".ljust(8), "Brand New".ljust(45), "New since last time"), "CON-013 a line: %r" % lines[0])
    check(lines[1] == "  %s %s %s" % ("UPDATED".ljust(8), "Alpha".ljust(45), "Updated 1.2.0.0 > 1.3.0.0"), "CON-013 a line: %r" % lines[1])
    check(len(lines) == 4, "CON-013 one line per change")


@test
def show_command():
    g = Game()
    g.run(r"""
    eq(T_console("modRevealShow"), "Mod Reveal window opened (close the console with ~ to use it).", "CON-014 answer")
    ok(ModRevealDisplay.isOpen(), "CON-014 the window is open")
    ok(T_logHas("[ModReveal] Window opened by console."), "CON-014 WIN-016 opened as source console")
    """)
    g = Game(setup="g_dedicatedServer = {}")
    g.run(r"""
    eq(T_console("modRevealShow"), "Not on a dedicated server: use modReveal or modRevealExport.", "CON-014 dedicated server")
    ok(not ModRevealDisplay.isOpen(), "CON-014 nothing opened"); eq(T.context, "PLAYER", "CON-014 no input context")
    """)


@test
def log_lines_have_the_prefix():
    g = Game(setup=FIRST, files=FILES, load_map=False)
    g.fail.add(OUT + "ModList.csv")
    g.run('T_listener():loadMap("map.i3d")')
    g.reload(SECOND)
    g.run(r"""for i = 1, 250 do T_frame(100) end
        PlayerInputComponent.registerGlobalPlayerActionEvents({}, nil)
        g_gui.visible = true; ModRevealDisplay.open("test"); g_gui.visible = false
        ModRevealDisplay.open("test"); ModRevealDisplay.close()""")
    lines = log(g)
    check(len(lines) > 20, "log lines: %d" % len(lines))
    bad = [l for l in lines if not l.startswith("[ModReveal] ")]
    check(not bad, "CON-020 lines without [ModReveal]: %s" % bad)


@test
def summary_line():
    g = Game(setup=FIRST, files=FILES)
    lines = log(g)
    check("[ModReveal] 7 mods and 1 DLC active (script mods: 1, maps: 1), 1 installed but not used. Game 1.5.0.1, Single player." in lines,
          "CON-021 summary: %s" % lines[:2])
    g = Game(setup='T.active = {T_mod("FS25_A"), T_mod("pdlc_a"), T_mod("pdlc_b")}; g_server = nil; g_currentMission.missionDynamicInfo.isMultiplayer = true')
    check("[ModReveal] 1 mods and 2 DLC active (script mods: 0, maps: 0), ? installed but not used. Game 1.5.0.1, Multiplayer." in log(g),
          "CON-021 not used unknown: %s" % log(g)[:2])


@test
def warning_lines():
    g = Game(setup=FIRST, files=FILES)
    lines = log(g)
    i = lines.index("[ModReveal] 7 mods and 1 DLC active (script mods: 1, maps: 1), 1 installed but not used. Game 1.5.0.1, Single player.")
    check(lines[i + 1:i + 5] == ["[ModReveal]   not for multiplayer: Big Map (FS25_Map.zip)",
                                 "[ModReveal]   unzipped folder: FS25_Folder/",
                                 "[ModReveal]   possible duplicate: Twin (FS25_D1.zip)",
                                 "[ModReveal]   possible duplicate: twin (FS25_D2.zip)"], "CON-022 warning lines: %s" % lines[i + 1:i + 5])
    g = Game(setup='T.active = {T_mod("FS25_A")}')
    check(not any("not for multiplayer:" in l or "unzipped folder:" in l or "possible duplicate:" in l for l in log(g)),
          "CON-022 no warning lines when all is well")


@test
def change_lines():
    g = Game(setup=FIRST, files=FILES)
    check("[ModReveal] First visit here: the list is saved, changes show from the next load on." in log(g), "CON-023 first visit")
    g.reload()
    check("[ModReveal] No mod changes since last time." in log(g), "CON-023 no changes")
    g.run("T.log = {}")
    g.reload(SECOND)
    lines = log(g)
    i = lines.index("[ModReveal] Changed since last time:")
    check(lines[i + 1:i + 5] == ["[ModReveal]   %s Brand New (FS25_New.zip) New since last time" % "NEW".ljust(8),
                                 "[ModReveal]   %s Alpha (FS25_A.zip) Updated 1.2.0.0 > 1.3.0.0" % "UPDATED".ljust(8),
                                 "[ModReveal]   %s Big Map (FS25_Map.zip) Older version 2.0 > 1.9" % "OLDER".ljust(8),
                                 "[ModReveal]   %s Gone Soon (FS25_Gone.zip) No longer used" % "REMOVED".ljust(8)],
          "CON-023 change lines: %s" % lines[i + 1:i + 5])
    check("[ModReveal] First visit here: the list is saved, changes show from the next load on." not in lines, "CON-023 only one of the three")
