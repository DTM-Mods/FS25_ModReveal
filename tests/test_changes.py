"""What changed since the last load (docs/specs/changes.md)."""
import xml.etree.ElementTree as ET

from harness import OUT, Game, check, test

SAVED = OUT + "lastSeen_savegame3.xml"
FIRST = r"""T.active = {
    T_mod("FS25_A", {title = "Alpha", version = "1.0", fileHash = "h1"}),
    T_mod("FS25_B", {title = "Bravo", version = "2.0", fileHash = "h1"}),
    T_mod("FS25_C", {title = "Charlie", version = "1.0", fileHash = "h1"}),
    T_mod("FS25_D", {title = "Delta", version = "1.0"}),
    T_mod("FS25_E", {title = "Echo", version = "1.0", fileHash = "h1"}),
    T_mod("FS25_R", {title = "Romeo", version = "3.0", author = "Ra", fileHash = "hr"}),
    T_mod("FS25_Q", {title = "Quebec", version = NONE, author = NONE}),
    T_mod("pdlc_r", {title = "Removed DLC", version = "1.0"})}"""
SECOND = r"""T.active = {
    T_mod("FS25_A", {title = "Alpha", version = "1.1", fileHash = "h2"}),
    T_mod("FS25_B", {title = "Bravo", version = "1.9", fileHash = "h1"}),
    T_mod("FS25_C", {title = "Charlie", version = "1.0", fileHash = "h2"}),
    T_mod("FS25_D", {title = "Delta", version = "1.0", fileHash = "h2"}),
    T_mod("FS25_E", {title = "Echo", version = "1.0", fileHash = "h1"}),
    T_mod("FS25_N", {title = "November", version = "1.0"}),
    T_mod("pdlc_n", {title = "New DLC", version = "1.0"})}"""
KINDS = r"""function KINDS()
    local out = {}
    for _, e in ipairs(ModReveal.changes) do table.insert(out, e.change .. " " .. e.modName) end
    return table.concat(out, ",")
end"""


@test
def setup_key_per_savegame_or_server():
    g = Game()
    check(SAVED in g.vfs, "CHG-010 lastSeen_savegame<index>.xml in modSettings/FS25_ModReveal")
    check(OUT in g.vfs, "CHG-010 the folder is created")
    cases = [("g_currentMission.missionInfo.savegameIndex = nil", "savegame0"),
             ("g_server = nil; g_currentMission.missionDynamicInfo.serverName = 'My Server'", "server_My_Server"),
             ("g_server = nil; g_currentMission.missionDynamicInfo.serverName = '  '", "server_MapUS"),
             ("g_server = nil", "server_MapUS"),
             ("g_server = nil; g_currentMission.missionInfo.mapId = nil", "server_unknown"),
             ("g_server = nil; g_currentMission.missionDynamicInfo.serverName = 'DTM: Farm/1 [EU]-2'", "server_DTM__Farm_1__EU_-2"),
             ("g_server = nil; g_currentMission.missionDynamicInfo.serverName = string.rep('x', 100)", "server_" + "x" * 73)]
    for setup, key in cases:
        g = Game(setup=setup)
        check(g.ev("ModReveal.getSetupKey()") == key, "CHG-010 CHG-011 key %r, got %r" % (key, g.ev("ModReveal.getSetupKey()")))
        check(OUT + "lastSeen_%s.xml" % key in g.vfs, "CHG-010 file for " + key)
    check(len("server_" + "x" * 73) == 80, "CHG-011 80 characters")


@test
def saved_list_has_every_active_mod():
    g = Game(setup=FIRST + "\nT.active[1].author = 'Ann'")
    root = ET.fromstring(g.vfs[SAVED])
    check(root.tag == "modReveal", "CHG-012 root")
    rows = [m.attrib for m in root.findall("mod")]
    names = [r["name"] for r in rows]
    check(names == ["FS25_A", "FS25_B", "FS25_C", "FS25_D", "FS25_E", "FS25_Q", "FS25_R", "pdlc_r"],
          "CHG-012 mods in list order, then DLC: %s" % names)
    a = rows[0]
    check(a == {"name": "FS25_A", "title": "Alpha", "version": "1.0", "hash": "h1", "author": "Ann", "file": "FS25_A.zip"},
          "CHG-012 a mod's attributes: %s" % a)
    q = rows[5]
    check(q == {"name": "FS25_Q", "title": "Quebec", "version": "", "file": "FS25_Q.zip"},
          "CHG-012 no version: empty; no hash or author: left out: %s" % q)
    d = rows[7]
    check(d.get("dlc") == "true" and d.get("file") == "pdlc_r", "CHG-012 a DLC: %s" % d)
    check(all("dlc" not in r for r in rows[:7]), "CHG-012 #dlc only for DLC")
    # written again after every load, with the new list
    g.reload(SECOND)
    names = [m.get("name") for m in ET.fromstring(g.vfs[SAVED]).findall("mod")]
    check(names == ["FS25_A", "FS25_B", "FS25_C", "FS25_D", "FS25_E", "FS25_N", "pdlc_n"], "CHG-012 written again: %s" % names)


@test
def first_visit():
    g = Game(setup=FIRST)
    g.run(r"""
    ok(ModReveal.isFirstVisit, "CHG-014 first visit"); eq(#ModReveal.changes, 0, "CHG-014 no changes")
    for _, e in ipairs(ModReveal.mods) do eq(e.change, nil, "CHG-014 no change on " .. e.modName) end
    """)
    check(SAVED in g.vfs, "CHG-014 the file is written")
    g.reload()
    g.run('ok(not ModReveal.isFirstVisit, "CHG-014 the second load is no first visit"); eq(#ModReveal.changes, 0, "same mods: no changes")')


@test
def kinds_of_change_and_order():
    g = Game(setup=FIRST)
    g.reload(SECOND)
    g.run(KINDS + r"""
    eq(KINDS(), "NEW pdlc_n,NEW FS25_N,UPDATED FS25_A,OLDER FS25_B,CHANGED FS25_C,REMOVED FS25_Q,REMOVED pdlc_r,REMOVED FS25_R",
       "CHG-020 CHG-021 CHG-022 CHG-023 CHG-024 kinds and order")
    local byName = {}
    for _, e in ipairs(ModReveal.changes) do byName[e.modName] = e end
    eq(byName.FS25_A.oldVersion, "1.0", "CHG-021 old version kept"); eq(byName.FS25_B.oldVersion, "2.0", "CHG-021 old version of an older one")
    eq(byName.FS25_N.isActive, true, "CHG-020 a new mod is active"); ok(byName.pdlc_n.isDLC, "CHG-020 a new DLC")
    eq(byName.FS25_D, nil, "CHG-022 no saved hash: no change"); eq(byName.FS25_E, nil, "CHG-022 same version and hash: no change")
    local r = byName.FS25_R
    eq(r.title, "Romeo", "CHG-023 saved title"); eq(r.version, "3.0", "CHG-023 saved version"); eq(r.author, "Ra", "CHG-023 saved author")
    eq(r.hash, "hr", "CHG-023 saved hash"); eq(r.fileName, "FS25_R.zip", "CHG-023 saved file"); eq(r.isActive, false, "CHG-023 not active")
    eq(r.isDLC, false, "CHG-023 not a DLC"); ok(byName.pdlc_r.isDLC, "CHG-023 DLC flag kept"); eq(byName.pdlc_r.fileName, "pdlc_r", "CHG-023 DLC file")
    local c = ModReveal.summary.changes
    eq(c.new, 2, "LIST-071 new"); eq(c.updated, 3, "LIST-071 updated = UPDATED + OLDER + CHANGED"); eq(c.removed, 3, "LIST-071 removed")
    """)


@test
def removed_from_a_hand_made_file():
    saved = ('<modReveal><mod name="FS25_X" version="1"/><mod title="no name"/><mod name="pdlc_y" dlc="true"/>'
             '<mod name="FS25_Z" title="Zulu" file="FS25_Z/"/></modReveal>')
    g = Game(setup='T.active = {}', files={SAVED: saved})
    g.run(KINDS + r"""
    eq(KINDS(), "REMOVED FS25_X,REMOVED pdlc_y,REMOVED FS25_Z", "CHG-013 every entry read, the nameless one skipped")
    local x, y, z = ModReveal.changes[1], ModReveal.changes[2], ModReveal.changes[3]
    eq(x.title, "FS25_X", "CHG-013 no title: the name"); eq(x.fileName, "FS25_X.zip", "CHG-023 no file: <name>.zip for a mod")
    eq(y.fileName, "pdlc_y", "CHG-023 no file: the name for a DLC"); eq(z.fileName, "FS25_Z/", "CHG-023 the saved file")
    """)


@test
def comparing_versions():
    g = Game()
    for a, b, want in [("1.10.0.0", "1.9.0.0", 1), ("1.9.0.0", "1.10.0.0", -1), ("2", "1.9.9", 1), ("1.0.0.0", "1.0.0.0", 0),
                       ("1.0", "1.0.0", -1), ("1.0.0", "1.0", 1), ("1.2a", "1.2b", -1), ("beta", "alpha", 1),
                       ("1.0.1", "1.0", 1), ("v2", "1.5", 1)]:
        got = g.ev('ModReveal.compareVersions("%s", "%s")' % (a, b))
        check(got == want, "CHG-030 compare %s with %s: %s, got %s" % (a, b, want, got))
    check(g.ev("ModReveal.compareVersions(nil, '')") == 0, "CHG-030 a missing version is an empty text")
    check(g.ev("ModReveal.compareVersions(nil, '1')") == -1, "CHG-030 a missing version is lower")


@test
def change_texts():
    g = Game()
    g.run(r"""
    local T_ = ModReveal.getChangeText
    eq(T_({change = "NEW"}), "New since last time", "CHG-040 new")
    eq(T_({change = "UPDATED", oldVersion = "1.0", version = "1.1"}), "Updated 1.0 > 1.1", "CHG-040 updated")
    eq(T_({change = "OLDER", oldVersion = "2.0", version = "1.9"}), "Older version 2.0 > 1.9", "CHG-040 older")
    eq(T_({change = "UPDATED"}), "Updated ? > ?", "CHG-040 ? for missing versions")
    eq(T_({change = "OLDER", oldVersion = "2"}), "Older version 2 > ?", "CHG-040 ? for a missing new version")
    eq(T_({change = "CHANGED"}), "Same version, different file", "CHG-040 changed")
    eq(T_({change = "REMOVED"}), "No longer used", "CHG-040 removed"); eq(T_({}), nil, "no change, no text")
    """)


@test
def message_on_screen_after_8_seconds():
    g = Game(setup=FIRST)
    g.reload(SECOND)
    g.run(r"""
    eq(#T.notifications, 0, "CHG-050 not at once")
    for i = 1, 79 do T_frame(100) end
    eq(#T.notifications, 0, "CHG-050 not before 8 seconds")
    T_frame(100)
    eq(#T.notifications, 1, "CHG-050 after 8 seconds")
    eq(T.notifications[1].kind, FSBaseMission.INGAME_NOTIFICATION_INFO, "CHG-050 an info notification")
    eq(T.notifications[1].message, "Mod Reveal: 3 updated, 2 new, 3 removed since last time. Left Alt + I shows them.", "CHG-050 the message")
    for i = 1, 200 do T_frame(100) end
    eq(#T.notifications, 1, "CHG-050 only once")
    """)


@test
def no_message_when_not_needed():
    # first visit
    g = Game(setup=FIRST)
    g.run('for i = 1, 200 do T_frame(100) end; eq(#T.notifications, 0, "CHG-051 no message on a first visit")')
    # no changes
    g.reload()
    g.run('for i = 1, 200 do T_frame(100) end; eq(#T.notifications, 0, "CHG-051 no message without changes")')
    # dedicated server
    g = Game(setup=FIRST + "\ng_dedicatedServer = {}")
    g.reload(SECOND)
    g.run(r"""for i = 1, 200 do T_frame(100) end; eq(#T.notifications, 0, "CHG-051 no message on a dedicated server")
        ok(#ModReveal.changes > 0, "there are changes")""")
    # map left before the 8 seconds
    g = Game(setup=FIRST)
    g.reload(SECOND)
    g.run(r"""T_frame(4000); T_listener():deleteMap(); ModReveal:update(5000)
        eq(#T.notifications, 0, "CHG-051 no message after leaving the map")""")
