"""What each mod has in the savegame (docs/specs/usage.md)."""
from harness import Game, check, mod_files, test
from test_list import BY_NAME

WORLD = r"""T.active = {T_mod("FS25_A"), T_mod("FS25_B"), T_mod("FS25_Idle"), T_mod("FS25_Script"), T_mod("FS25_Spec"),
    T_mod("FS25_Map"), T_mod("FS25_NoStore"), T_mod("pdlc_shop")}
T.all = {T.active[1], T_mod("FS25_Unused")}
g_storeManager.items = {
    {customEnvironment = "FS25_A", name = "Tractor A"}, {customEnvironment = "FS25_A", name = "Trailer A", showInStore = true},
    {customEnvironment = "FS25_Idle", name = "Silo"}, {customEnvironment = "FS25_Script", name = "Tool"},
    {customEnvironment = "FS25_Spec", name = "Spec thing"}, {customEnvironment = "FS25_Map", name = "Map shed"},
    {customEnvironment = "pdlc_shop", name = "DLC thing"}, {customEnvironment = "FS25_Unused", name = "Unused thing"},
    {name = "Base game thing"}, {customEnvironment = "", name = "Empty env"}, 5}
g_currentMission.vehicleSystem.vehicles = {T_obj("FS25_A", 1), T_obj("FS25_A", 2), T_obj("FS25_A", 1), T_obj(nil, 1),
    T_obj("FS25_B", 1), 5, {customEnvironment = "FS25_A"}}
g_currentMission.placeableSystem.placeables = {T_obj("FS25_A", 1), T_obj("FS25_B", 2), T_obj("", 1)}
g_currentMission.handToolSystem.handTools = {T_obj("FS25_A", 1)}
g_currentMission.missionInfo.customEnvironment = "FS25_Map"
"""
FILES = {**mod_files("FS25_Script", multiplayer=True, scripts=1), **mod_files("FS25_Spec", multiplayer=True, specs=1)}


@test
def counts_per_mod():
    g = Game(setup=WORLD, files=FILES)
    g.run(BY_NAME + r"""
    ModReveal.computeUsage()
    local a, b = M("FS25_A").usage, M("FS25_B").usage
    eq(a.storeItems, 2, "USE-010 store items by customEnvironment")
    eq(a.vehicles, 4, "USE-010 vehicles and pallets (an object without an owner counts too)")
    eq(a.placeables, 1, "USE-010 buildings"); eq(a.handTools, 1, "USE-010 hand tools")
    eq(b.storeItems, 0, "USE-010 no store items"); eq(b.vehicles, 1, "USE-010 B's vehicle"); eq(b.placeables, 1, "USE-010 B's building")
    eq(M("FS25_A").inGame, 6, "USE-011 in game = vehicles + buildings + hand tools, not store items")
    eq(M("FS25_B").inGame, 2, "USE-011 B in game")
    eq(M("FS25_Idle").inGame, 0, "USE-011 nothing in game"); eq(M("FS25_Idle").usage.storeItems, 1, "USE-010 idle's store item")
    eq(M("pdlc_shop").usage.storeItems, 1, "USE-010 DLC counted too")
    eq(M("FS25_Unused").usage, nil, "USE-010 not used mods are not counted")
    """)


@test
def missing_managers_are_skipped():
    for setup in ("g_storeManager = nil", "g_storeManager = {}", "g_storeManager.getItems = function() return nil end",
                  "g_currentMission.vehicleSystem = nil; g_currentMission.placeableSystem = {}; g_currentMission.handToolSystem = {handTools = 7}"):
        g = Game(setup=WORLD + setup, files=FILES)
        g.run(BY_NAME + 'ModReveal.computeUsage(); ok(ModReveal.usageReady, "USE-010 counted without %s")' % setup.replace('"', "'"))
    g = Game(setup=WORLD + "g_storeManager = nil", files=FILES)
    g.run(BY_NAME + r"""ModReveal.computeUsage(); eq(M("FS25_A").usage.storeItems, 0, "USE-010 no store")
        eq(M("FS25_A").inGame, 6, "USE-010 the vehicles still count")""")
    g = Game(setup=WORLD + "g_currentMission.vehicleSystem = nil", files=FILES)
    g.run(BY_NAME + r"""ModReveal.computeUsage(); eq(M("FS25_A").usage.vehicles, 0, "USE-010 no vehicle system")
        eq(M("FS25_A").inGame, 2, "USE-010 buildings and hand tools still count"); eq(M("FS25_A").usage.storeItems, 2, "USE-010 store still counts")""")
    g = Game(setup=WORLD, files=FILES)
    g.run(BY_NAME + r"""g_currentMission = nil; ModReveal.computeUsage()
        eq(M("FS25_A").usage.storeItems, 2, "USE-010 without a mission the store still counts"); eq(M("FS25_A").inGame, 0, "USE-010 nothing in game")""")


@test
def yours():
    g = Game(setup=WORLD, files=FILES)
    g.run(BY_NAME + r"""
    ModReveal.computeUsage()
    local a = M("FS25_A").usage
    eq(a.ownVehicles, 2, "USE-012 own vehicles (farm 1), not farm 2, not without an owner function")
    eq(a.ownPlaceables, 1, "USE-012 own buildings"); eq(a.ownHandTools, 1, "USE-012 own hand tools")
    eq(M("FS25_A").ownInGame, 4, "USE-012 yours in game"); eq(M("FS25_B").ownInGame, 1, "USE-012 B: the vehicle, not farm 2's building")
    eq(ModReveal.myFarmId, 1, "USE-012 the player's farm")
    """)
    for setup, why in (("g_dedicatedServer = {}", "on a dedicated server"),
                       ("g_currentMission.playerFarmId = 0", "for the spectator farm"),
                       ("g_currentMission.getFarmId = nil", "without the player's farm")):
        g = Game(setup=WORLD + setup, files=FILES)
        g.run(BY_NAME + r"""ModReveal.computeUsage()
            eq(M("FS25_A").ownInGame, 0, "USE-012 nothing is yours %s"); eq(M("FS25_A").inGame, 6, "USE-012 still counted")""" % why)
    # the spectator farm doesn't own what has no owner farm (0) either
    g = Game(setup=WORLD + "g_currentMission.playerFarmId = 0; g_currentMission.vehicleSystem.vehicles = {T_obj('FS25_A', 0), T_obj('FS25_A', 0)}",
             files=FILES)
    g.run(BY_NAME + r"""ModReveal.computeUsage()
        eq(M("FS25_A").usage.vehicles, 2, "counted"); eq(M("FS25_A").ownInGame, 0, "USE-012 nothing is yours for the spectator farm (0)")
        eq(ModReveal.myFarmId, nil, "USE-012 the spectator farm counts no yours at all, as on a dedicated server")
        eq(ModReveal.getInGameText(M("FS25_A")), "4", "USE-012 USE-030 no yours in the short text")""")


@test
def shop_names_first_8():
    g = Game(setup=r"""T.active = {T_mod("FS25_Shop")}
    g_storeManager.items = {}
    for i = 1, 12 do
        local item = {customEnvironment = "FS25_Shop", name = "  Item   " .. i .. " "}
        if i == 2 then item.showInStore = false end
        if i == 3 then item.name = nil end
        if i == 4 then item.name = "   " end
        table.insert(g_storeManager.items, item)
    end""")
    g.run(BY_NAME + r"""
    ModReveal.computeUsage()
    local u = M("FS25_Shop").usage
    eq(u.storeItems, 12, "USE-010 every store item counts")
    eq(table.concat(u.shopNames, ","), "Item 1,Item 5,Item 6,Item 7,Item 8,Item 9,Item 10,Item 11",
       "USE-013 the first 8 names shown in the shop, cleaned, in order")
    """)
    # only the store's list is read, in its order: a field beside the list is no store item
    g = Game(setup=r"""T.active = {T_mod("FS25_Shop")}
    g_storeManager.items = {{customEnvironment = "FS25_Shop", name = "First"}, {customEnvironment = "FS25_Shop", name = "Second"}}
    g_storeManager.items.extra = {customEnvironment = "FS25_Shop", name = "Not in the list"}""")
    g.run(BY_NAME + r"""
    ModReveal.computeUsage()
    eq(M("FS25_Shop").usage.storeItems, 2, "USE-010 the items of the store's list only")
    eq(table.concat(M("FS25_Shop").usage.shopNames, ","), "First,Second", "USE-010 USE-013 in the list's order")
    """)


@test
def nothing_in_game():
    g = Game(setup=WORLD, files=FILES)
    g.run(BY_NAME + r"""
    eq(M("FS25_Idle").isIdle, false, "USE-014 not before counting")
    ModReveal.computeUsage()
    ok(M("FS25_Idle").isIdle, "USE-014 only shop items, nothing in game")
    ok(not M("FS25_A").isIdle, "USE-014 something in game"); ok(not M("FS25_B").isIdle, "USE-014 no store items")
    ok(not M("FS25_Script").isIdle, "USE-014 scripts"); ok(not M("FS25_Spec").isIdle, "USE-014 specializations")
    ok(not M("FS25_Map").isIdle, "USE-014 the map being played"); ok(M("FS25_Map").isCurrentMap, "USE-014 the current map")
    ok(not M("FS25_A").isCurrentMap, "USE-014 only the current map")
    ok(not M("FS25_NoStore").isIdle, "USE-014 no store items"); ok(not M("pdlc_shop").isIdle, "USE-014 never a DLC")
    ok(not M("FS25_Unused").isIdle, "USE-014 never a not used mod")
    eq(ModReveal.summary.idle, 1, "USE-014 LIST-070 one mod with nothing in game")
    """)
    # inactive entries are never idle, whatever they have
    g.run(r"""local e = ModReveal.newEntry({modName = "FS25_Idle"}, false); e.numStoreItems = 1
        ModReveal.mods = {e}; ModReveal.dlcs = {}; ModReveal.computeUsage(); ok(not e.isIdle, "USE-014 not active: never idle")""")


@test
def counted_20_seconds_after_load():
    g = Game(setup=WORLD, files=FILES)
    check(g.writes.count("/profile/modSettings/FS25_ModReveal/ModList.txt") == 1, "written once at load")
    check("In game =" not in g.text("ModList.txt"), "USE-020 not counted at load")
    g.run(BY_NAME + r"""
    ok(not ModReveal.usageReady, "USE-020 nothing counted when the map loads"); eq(M("FS25_A").usage, nil, "USE-020 no usage yet")
    for i = 1, 199 do T_frame(100) end
    ok(not ModReveal.usageReady, "USE-020 not before 20 seconds")
    T_frame(100)
    ok(ModReveal.usageReady, "USE-020 counted after 20 seconds"); eq(M("FS25_A").inGame, 6, "USE-020 counted")
    ok(T_logHas("[ModReveal] Counted what each mod has in this savegame: 1 mods add shop items but have nothing in it."), "USE-020 the log line")
    """)
    check(g.writes.count("/profile/modSettings/FS25_ModReveal/ModList.txt") == 2, "USE-020 FILE-010 ModList.txt written again")
    check(g.writes.count("/profile/modSettings/FS25_ModReveal/ModList.csv") == 2, "USE-020 FILE-010 ModList.csv written again")
    check("In game =" in g.text("ModList.txt"), "USE-020 with the counts")
    g.run('for i = 1, 300 do T_frame(100) end')
    check(g.writes.count("/profile/modSettings/FS25_ModReveal/ModList.txt") == 2, "USE-020 only once")


@test
def counted_again_on_open_and_write():
    g = Game(setup=WORLD, files=FILES)
    g.run(BY_NAME + r"""
    ModReveal.export()
    eq(M("FS25_A").usage, nil, "USE-021 a write before the first count doesn't count")
    ModRevealDisplay.open("test")
    ok(ModReveal.usageReady, "USE-021 opening the window counts"); eq(M("FS25_A").inGame, 6, "USE-021 counted on open")
    ModRevealDisplay.close()
    table.insert(g_currentMission.vehicleSystem.vehicles, T_obj("FS25_A", 1))
    ModRevealDisplay.open("test")
    eq(M("FS25_A").inGame, 7, "USE-021 counted again on every open")
    ModRevealDisplay.close()
    table.insert(g_currentMission.vehicleSystem.vehicles, T_obj("FS25_A", 1))
    ModReveal.export()
    eq(M("FS25_A").inGame, 8, "USE-021 every write counts again once counted")
    """)
    g = Game(setup=WORLD + "g_dedicatedServer = {}", files=FILES)
    g.run(r"""ModRevealDisplay.open("test"); ok(not ModReveal.usageReady, "USE-021 a dedicated server doesn't count on open")""")


@test
def leaving_cancels_the_count():
    g = Game(setup=WORLD, files=FILES)
    g.run(r"""T_frame(10000); T_listener():deleteMap(); ModReveal:update(15000)
        ok(not ModReveal.usageReady, "USE-022 no count after leaving the map")""")
    check(g.writes.count("/profile/modSettings/FS25_ModReveal/ModList.txt") == 1, "USE-022 no second write")


@test
def in_game_text():
    g = Game(setup=WORLD, files=FILES)
    g.run(BY_NAME + r"""
    local t = ModReveal.getInGameText
    eq(t(M("FS25_A")), "-", "USE-030 - before the first count")
    ModReveal.computeUsage()
    eq(t(M("FS25_A")), "6 (4 yours)", "USE-030 with yours")
    eq(t(M("FS25_Map")), "map", "USE-030 the map being played")
    eq(t(M("FS25_NoStore")), "-", "USE-030 neither store items nor anything in game")
    eq(t(M("FS25_Idle")), "0", "USE-030 store items, nothing in game: the number")
    g_currentMission.vehicleSystem.vehicles = {T_obj("FS25_B", 2)}; g_currentMission.placeableSystem.placeables = {}
    ModReveal.computeUsage()
    eq(t(M("FS25_B")), "1", "USE-030 nothing yours: the number")
    """)
    g = Game(setup=WORLD + "g_dedicatedServer = {}", files=FILES)
    g.run(BY_NAME + 'ModReveal.computeUsage(); eq(ModReveal.getInGameText(M("FS25_A")), "6", "USE-030 a dedicated server: the number")')
