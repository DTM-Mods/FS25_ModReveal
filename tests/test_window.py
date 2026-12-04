"""The window (docs/specs/window.md)."""
from harness import OUT, Game, check, mod_files, test
from test_files import FILES, FIRST, SECOND

HELP = r"""
-- the title in the details panel = the selected row ("" when nothing is selected)
function SEL()
    T_draw()
    for _, t in ipairs(T.texts) do if t.size == 22 / 1080 then return t.text end end
    return ""
end
function TAB() local tab = ModRevealDisplay.getTab(); return tab end
function SEARCH() local _, search = ModRevealDisplay.getTab(); return search end
function LIST() local out = {}; for _, e in ipairs(ModRevealDisplay.getList()) do table.insert(out, e.title) end; return table.concat(out, ",") end
function OPEN() g_time = g_time + 1000; T_console("modRevealShow"); T_draw() end
function CLOSE() g_time = g_time + 1000; ModRevealDisplay.close() end
-- the tags of the row with this title, left to right
function TAGS(title)
    T_draw()
    local row = nil
    for _, t in ipairs(T.texts) do if t.text == title and t.size == 18 / 1080 and math.abs(t.x - 225 / 1920) < 1e-9 then row = t end end
    if row == nil then error("row not drawn: " .. title, 2) end
    local tags = {}
    for _, t in ipairs(T.texts) do
        if t.size == 14 / 1080 and math.abs(t.y - row.y) < 20 / 1080 then table.insert(tags, t.text) end
    end
    return table.concat(tags, ",")
end
-- the text drawn in a column (x offset from the list's left edge) on the row with this title
function CELL(title, offset)
    T_draw()
    local row = nil
    for _, t in ipairs(T.texts) do if t.text == title and math.abs(t.x - 225 / 1920) < 1e-9 then row = t end end
    if row == nil then error("row not drawn: " .. title, 2) end
    for _, t in ipairs(T.texts) do
        if math.abs(t.x - (165 + offset) / 1920) < 1e-9 and math.abs(t.y - row.y) < 3 / 1080 then return t end
    end
    return nil
end
"""
COL_INGAME, COL_VERSION, COL_AUTHOR, COL_FILE = 740, 880, 1070, 1265
MANY = "T.active = {}\nfor i = 1, 30 do table.insert(T.active, T_mod(string.format('FS25_M%02d', i), {title = string.format('Mod %02d', i)})) end\n"


def second():
    g = Game(setup=FIRST, files=FILES)
    g.reload(SECOND + "T.all = {T.active[1], T_mod('FS25_U', {title = 'Unused Mod', version = '9', isMultiplayerSupported = false})}")
    g.run(HELP)
    return g


# ---------------------------------------------------------------- opening and closing
@test
def toggle_action_registered():
    g = Game()
    g.run(HELP + r"""
    PlayerInputComponent.registerGlobalPlayerActionEvents({}, nil)
    local e = T.events.PLAYER.MR_TOGGLE
    eq(e.target, ModRevealDisplay, "WIN-010 target")
    eq(e.triggerUp, false, "WIN-010 not on release"); eq(e.triggerDown, true, "WIN-010 on press"); eq(e.triggerAlways, false, "WIN-010 once per press")
    eq(e.startActive, true, "WIN-010 active")
    eq(T.visible["PLAYER:MR_TOGGLE"], true, "WIN-010 shown in the F1 help box"); eq(T.priority["PLAYER:MR_TOGGLE"], GS_PRIO_VERY_LOW, "WIN-010 lowest priority")
    ok(T_logHas("[ModReveal] Key binding MR_TOGGLE registered for on foot: yes"), "WIN-010 log on foot")
    PlayerInputComponent.registerGlobalPlayerActionEvents({}, nil)
    eq(T_logCount("[ModReveal] Key binding MR_TOGGLE registered for on foot: yes"), 1, "WIN-010 logged once per context")
    PlayerInputComponent.registerGlobalPlayerActionEvents({}, "VEHICLE")
    ok(T_logHas("[ModReveal] Key binding MR_TOGGLE registered for VEHICLE: yes"), "WIN-010 log per context")
    T_press("MR_TOGGLE")
    ok(ModRevealDisplay.isOpen(), "WIN-010 the action opens the window")
    ok(T_logHas("[ModReveal] Window opened by key binding."), "WIN-016 opened by the key binding")
    g_time = g_time + 1000; T_press("MR_TOGGLE")
    ok(not ModRevealDisplay.isOpen(), "WIN-010 and closes it")
    """)
    g = Game(setup="GS_PRIO_VERY_LOW = nil")
    g.run('PlayerInputComponent.registerGlobalPlayerActionEvents({}, nil); eq(T.priority["PLAYER:MR_TOGGLE"], nil, "WIN-010 no priority without GS_PRIO_VERY_LOW")')
    g = Game(setup="T.noEventId = true")
    g.run(r"""PlayerInputComponent.registerGlobalPlayerActionEvents({}, nil)
        ok(T_logHas("[ModReveal] Key binding MR_TOGGLE registered for on foot: NO (another action may own the key)"), "WIN-010 no event")
        eq(next(T.visible), nil, "WIN-010 no event, nothing to show")""")
    g = Game(setup="InputAction.MR_TOGGLE = nil")
    g.run(r"""PlayerInputComponent.registerGlobalPlayerActionEvents({}, nil); PlayerInputComponent.registerGlobalPlayerActionEvents({}, "V")
        eq(T_logCount("[ModReveal] Key binding MR_TOGGLE is unknown to the game; Left Alt + I still works through the keyboard watch."), 1,
           "WIN-010 unknown action: logged once")
        eq(T.events.PLAYER, nil, "WIN-010 nothing registered")""")


@test
def keyboard_watch():
    g = Game()
    g.run(HELP + r"""
    local I, ALT = Input.KEY_i, Input.MOD_LALT
    T_key(0, I, ALT, true)
    ok(ModRevealDisplay.isOpen(), "WIN-011 Left Alt + I opens"); ok(T_logHas("[ModReveal] Window opened by keyboard watch."), "WIN-011 source")
    g_time = g_time + 1000; T_key(0, I, ALT, true)
    ok(ModRevealDisplay.isOpen(), "WIN-011 once per press: held down doesn't close")
    T_key(0, I, ALT, false); g_time = g_time + 1000; T_key(0, I, ALT, true)
    ok(not ModRevealDisplay.isOpen(), "WIN-011 the next press closes")
    T_key(0, I, ALT, false)
    for _, mod in ipairs({Input.MOD_LCTRL, Input.MOD_RCTRL, Input.MOD_LSHIFT, Input.MOD_RSHIFT}) do
        g_time = g_time + 1000; T_key(0, I, ALT + mod, true); T_key(0, I, ALT + mod, false)
        ok(not ModRevealDisplay.isOpen(), "WIN-011 not with Ctrl or Shift held (" .. mod .. ")")
    end
    g_time = g_time + 1000; T_key(105, I, 0, true); T_key(105, I, 0, false)
    g_time = g_time + 1000; T_key(0, I, Input.MOD_RALT, true); T_key(0, I, Input.MOD_RALT, false)
    ok(not ModRevealDisplay.isOpen(), "WIN-011 only with Left Alt")
    g_gui.visible = true
    g_time = g_time + 1000; T_key(0, I, ALT, true); T_key(0, I, ALT, false)
    ok(not ModRevealDisplay.isOpen(), "WIN-011 not while a menu or the chat is shown")
    ok(not T_logStarting("[ModReveal] Not opened"), "WIN-011 the watch doesn't even try")
    g_gui.visible = false
    g_time = g_time + 1000; T_key(0, I, ALT, true)
    ok(ModRevealDisplay.isOpen(), "WIN-011 opens again once the menu is gone")
    eq(SEARCH(), "", "WIN-011 the key isn't typed")
    """)


@test
def toggles_within_250_ms_ignored():
    g = Game()
    g.run(HELP + r"""
    PlayerInputComponent.registerGlobalPlayerActionEvents({}, nil)
    g_time = 5000
    T_key(0, Input.KEY_i, Input.MOD_LALT, true); T_press("MR_TOGGLE")
    ok(ModRevealDisplay.isOpen(), "WIN-012 the key binding seeing the same press doesn't close it")
    g_time = 5249; T_press("MR_TOGGLE")
    ok(ModRevealDisplay.isOpen(), "WIN-012 still within 250 ms")
    g_time = 5250; T_press("MR_TOGGLE")
    ok(not ModRevealDisplay.isOpen(), "WIN-012 250 ms later it toggles")
    """)


@test
def not_over_menus():
    g = Game()
    g.run(HELP + r"""
    PlayerInputComponent.registerGlobalPlayerActionEvents({}, nil)
    g_gui.visible = true; g_time = 1000; T_press("MR_TOGGLE")
    ok(not ModRevealDisplay.isOpen(), "WIN-013 not while a menu is shown")
    ok(T_logHas("[ModReveal] Not opened (key binding): ChatDialog is open."), "WIN-013 log")
    g_gui.currentGuiName = nil; g_time = 2000; T_console("modRevealShow")
    ok(T_logHas("[ModReveal] Not opened (console): a menu is open."), "WIN-013 log without a menu name")
    g_gui.visible = false; g_time = 3000; T_press("MR_TOGGLE")
    ok(ModRevealDisplay.isOpen(), "opened")
    g_gui.visible = true; T_frame()
    ok(not ModRevealDisplay.isOpen(), "WIN-013 closes when a menu comes up"); eq(T.context, "PLAYER", "WIN-013 WIN-014 context given back")
    g_gui.visible = false; g_time = 4000; T_press("MR_TOGGLE"); ok(ModRevealDisplay.isOpen(), "opened again")
    g_gui = nil; T_frame(); ok(ModRevealDisplay.isOpen(), "WIN-013 without a GUI manager the open window stays open, nothing fails")
    """)


@test
def own_input_context():
    g = Game()
    g.run(HELP + r"""
    T_console("modRevealShow")
    eq(T.context, "MOD_REVEAL", "WIN-014 own input context")
    local names = {}
    for action, e in pairs(T.events.MOD_REVEAL) do
        table.insert(names, action)
        eq(T.visible["MOD_REVEAL:" .. action], false, "WIN-014 hidden from the key help: " .. action)
        eq(e.triggerUp, false, "WIN-014 not on release: " .. action); eq(e.triggerDown, true, "WIN-014 on press: " .. action)
        eq(e.triggerAlways, action == "UD", "WIN-014 only up / down fires every frame: " .. action)
    end
    table.sort(names)
    eq(table.concat(names, ","), "EXTRA1,EXTRA2,LR,MENU_BACK,MR_TOGGLE,NEXT,PREV,UD", "WIN-014 only its own actions")
    eq(T.cursor, true, "WIN-014 the mouse cursor shows")
    T_press("MENU_BACK")
    eq(T.context, "PLAYER", "WIN-014 the previous context"); eq(T.cursor, false, "WIN-014 the cursor hidden")
    ModRevealDisplay.close()
    eq(T.context, "PLAYER", "WIN-014 closing a closed window changes nothing")
    """)


@test
def hud_hidden_while_open():
    g = Game()
    g.run(HELP + r"""
    local hud = g_currentMission.hud
    OPEN(); eq(hud.visible, false, "WIN-015 the HUD is hidden"); ok(ModRevealDisplay.isHudHidden(), "WIN-015 hidden by the window")
    CLOSE(); eq(hud.visible, true, "WIN-015 shown again"); ok(not ModRevealDisplay.isHudHidden(), "WIN-015 no longer hidden by the window")
    hud.visible = false
    OPEN(); CLOSE(); eq(hud.visible, false, "WIN-015 a HUD the player had hidden stays hidden")
    hud.visible = true; hud.getIsVisible = nil
    OPEN(); eq(hud.visible, false, "WIN-015 without getIsVisible the HUD counts as shown"); CLOSE(); eq(hud.visible, true, "WIN-015 and comes back")
    g_currentMission.hud = {}
    OPEN(); CLOSE(); ok(true, "WIN-015 a HUD without setIsVisible")
    g_currentMission.hud = nil
    OPEN(); ok(ModRevealDisplay.isOpen(), "WIN-015 without a HUD"); CLOSE()
    """)


@test
def opens_on_changes_when_fresh():
    g = second()
    g.run(r"""
    OPEN(); eq(TAB(), 4, "WIN-016 the Changes tab while the change message is pending")
    T_press("LR", 1); eq(TAB(), 1, "moved to the first tab"); CLOSE()
    OPEN(); eq(TAB(), 4, "WIN-016 again while the message is pending"); CLOSE()
    for i = 1, 90 do T_frame(100) end
    eq(#T.notifications, 1, "the message showed")
    OPEN(); T_press("LR", 1); eq(TAB(), 1, "first tab"); CLOSE()
    OPEN(); eq(TAB(), 1, "WIN-016 afterwards it opens where it was left")
    eq(T_logCount("[ModReveal] Window opened by console."), 1, "WIN-016 logged once per source")
    """)
    g = second()
    g.run(r"""for i = 1, 90 do T_frame(100) end
        OPEN(); eq(TAB(), 4, "WIN-016 the first open of the session with changes"); T_press("LR", -1); CLOSE()
        OPEN(); eq(TAB(), 3, "WIN-016 then where it was left")""")
    g = Game(setup=FIRST, files=FILES)
    g.run(HELP + 'OPEN(); eq(TAB(), 1, "WIN-016 a first visit opens on the active mods")')
    g.reload()
    g.run(HELP + 'OPEN(); eq(TAB(), 1, "WIN-016 no changes: the active mods")')


@test
def esc_clears_search_then_closes():
    g = Game(setup=FIRST, files=FILES)
    g.run(HELP + r"""
    OPEN(); T_type("tw"); eq(SEARCH(), "tw", "typed")
    T_press("MENU_BACK"); eq(SEARCH(), "", "WIN-017 Esc clears the search"); ok(ModRevealDisplay.isOpen(), "WIN-017 and stays open")
    T_press("MENU_BACK"); ok(not ModRevealDisplay.isOpen(), "WIN-017 the next Esc closes")
    """)


@test
def leaving_the_map_closes():
    g = Game()
    g.run(HELP + r"""
    OPEN(); T_listener():deleteMap()
    ok(not ModRevealDisplay.isOpen(), "WIN-018 closed"); eq(T.context, "PLAYER", "WIN-018 context given back")
    eq(g_currentMission.hud.visible, true, "WIN-018 HUD back"); eq(T.cursor, false, "WIN-018 cursor hidden")
    """)


@test
def drawn_once_after_the_mission():
    g = Game()
    g.run(HELP + r"""
    T_frame(); eq(T_draw(), 0, "WIN-019 nothing drawn while closed")
    OPEN()
    T_frame(); T_draw()
    eq(#T_findAll("MOD REVEAL"), 1, "WIN-019 drawn once per frame: the listener's draw stands back")
    T_frame(); T_frame()
    T.texts = {}; T_listener():draw(); eq(#T.texts, 0, "WIN-019 2 frames after the hook drew: still standing back")
    T_frame(); T_listener():draw(); ok(T_has("MOD REVEAL"), "WIN-019 3 frames without the hook: the listener draws")
    """)


# ---------------------------------------------------------------- tabs
@test
def tabs():
    g = second()
    g.run(r"""
    OPEN()
    for _, label in ipairs({"ACTIVE MODS (7)", "DLC (1)", "NOT USED (1)", "CHANGES (4)"}) do ok(T_has(label), "WIN-020 tab " .. label) end
    local sel, other = T_find("CHANGES (4)"), T_find("DLC (1)")
    eq(T_red(sel.color), 0.08, "WIN-020 selected tab: dark text"); eq(T_red(T_rectAt(sel.x, sel.y)), 0.85, "WIN-020 on gold")
    eq(T_red(other.color), 0.96, "WIN-020 other tabs: cream text"); eq(T_red(T_rectAt(other.x, other.y)), 0.12, "WIN-020 on green")
    """)
    g = Game(setup=FIRST + "T.all = nil", files=FILES)
    g.run(HELP + r"""OPEN(); ok(not T_starting("NOT USED"), "WIN-020 no NOT USED tab when unknown")
        T_press("LR", 1); T_press("LR", 1); eq(TAB(), 4, "WIN-020 WIN-021 the not used tab is skipped")""")


@test
def changing_tabs():
    g = second()
    g.run(r"""
    OPEN(); eq(TAB(), 4, "changes")
    T_press("LR", 1); eq(TAB(), 1, "WIN-021 right from the last goes round to the first")
    T_press("LR", -1); eq(TAB(), 4, "WIN-021 left from the first goes round to the last")
    T_press("LR", -1); eq(TAB(), 3, "WIN-021 left")
    T_press("LR", 0.4); T_press("LR", -0.5); eq(TAB(), 3, "WIN-021 only past half way")
    T_press("LR", 0.6); eq(TAB(), 4, "WIN-021 right")
    T_draw(); T_click("DLC (1)"); eq(TAB(), 2, "WIN-021 a click on a tab")
    T_click("ACTIVE MODS (7)"); eq(TAB(), 1, "WIN-021 click")
    T_press("UD", -1); g_time = g_time + 1000; T_press("UD", -1); eq(SEL(), "Brand New   (FS25_New)", "third row")
    T_press("LR", 1); T_press("LR", -1); eq(SEL(), "Alpha   (FS25_A)", "WIN-021 another tab selects its first row")
    T_press("NEXT"); T_frame(); eq(TAB(), 2, "WIN-021 RB"); T_press("PREV"); T_frame(); eq(TAB(), 1, "WIN-021 LB")
    """)


@test
def gamepad_buttons_wait_for_the_next_frame():
    g = second()
    g.run(r"""
    for i = 1, 90 do T_frame(100) end
    OPEN(); T_press("LR", 1); eq(TAB(), 1, "active tab")
    T_press("NEXT"); eq(TAB(), 1, "WIN-022 not at once"); T_frame(); eq(TAB(), 2, "WIN-022 in the next frame")
    T_press("NEXT"); T_key(101, 101, 0, true); T_frame()
    eq(TAB(), 2, "WIN-022 dropped when a letter was typed in the same frame"); eq(SEARCH(), "e", "WIN-022 the letter is typed")
    T_press("MENU_BACK")
    T_key(113, 113, 0, true); T_press("PREV"); T_frame()
    eq(TAB(), 2, "WIN-022 also when the letter came first"); eq(SEARCH(), "q", "typed q")
    T_press("MENU_BACK")
    T_press("EXTRA1"); T_draw(); ok(T_has("SORT: NAME"), "WIN-022 not at once")
    T_frame(); T_draw(); ok(T_has("SORT: IN GAME"), "WIN-022 WIN-040 the first extra button sorts")
    local writes = WRITES()
    T_press("EXTRA2"); eq(WRITES(), writes, "WIN-022 not at once"); T_frame(); eq(WRITES(), writes + 2, "WIN-022 WIN-090 the second extra button saves")
    T_press("NEXT"); T_press("MENU_BACK"); ok(not ModRevealDisplay.isOpen(), "closed"); T_frame(); OPEN(); T_frame()
    eq(TAB(), 2, "WIN-022 a button pressed before the window closed does nothing")
    """)


# ---------------------------------------------------------------- search
@test
def typing_searches():
    g = Game(setup=FIRST, files=FILES)
    g.run(HELP + r"""
    T_type("ab"); eq(SEARCH(), "", "WIN-030 no typing while closed")
    OPEN(); T_type("aB c"); eq(SEARCH(), "aB c", "WIN-030 typed, Shift allowed")
    T_key(65, 65, Input.MOD_LSHIFT, true); eq(SEARCH(), "aB cA", "WIN-030 Shift held types")
    for _, mod in ipairs({Input.MOD_LALT, Input.MOD_RALT, Input.MOD_LCTRL, Input.MOD_RCTRL}) do
        T_key(120, 120, mod, true); eq(SEARCH(), "aB cA", "WIN-030 no typing with Alt or Ctrl held (" .. mod .. ")")
    end
    T_key(120, 120, 0, false); eq(SEARCH(), "aB cA", "WIN-030 only on key down")
    T_key(31, 31, 0, true); T_key(127, 127, 0, true); eq(SEARCH(), "aB cA", "WIN-030 no control characters")
    T_key(228, 0, 0, true); eq(SEARCH(), "aB cA\195\164", "WIN-030 UTF-8 through unicodeToUtf8")
    T_key(0, Input.KEY_backspace, 0, true); eq(SEARCH(), "aB cA", "WIN-030 Backspace removes a whole UTF-8 character")
    T_key(0, Input.KEY_backspace, 0, true); eq(SEARCH(), "aB c", "WIN-030 Backspace")
    T_press("MENU_BACK"); T_key(0, Input.KEY_backspace, 0, true); eq(SEARCH(), "", "WIN-030 Backspace on an empty search")
    T_type(string.rep("x", 45)); eq(SEARCH(), string.rep("x", 40), "WIN-030 up to 40")
    T_press("MENU_BACK"); T_type(string.rep("x", 39)); T_key(228, 0, 0, true); eq(#SEARCH(), 41, "WIN-030 the 40th character")
    T_key(120, 120, 0, true); eq(#SEARCH(), 41, "WIN-030 no more after 40 characters")
    T_press("MENU_BACK"); for i = 1, 45 do T_key(228, 0, 0, true) end
    eq(SEARCH(), string.rep("\195\164", 40), "WIN-030 40 characters, not 40 bytes")
    """)
    g = Game(setup="unicodeToUtf8 = nil")
    g.run(HELP + r"""OPEN(); T_key(228, 0, 0, true); eq(SEARCH(), "", "WIN-030 without unicodeToUtf8 nothing above 127")
        T_key(65, 65, 0, true); eq(SEARCH(), "A", "WIN-030 ASCII as itself")""")


@test
def search_filters():
    g = Game(setup=FIRST, files=FILES)
    g.run(HELP + r"""
    OPEN(); T_press("UD", -1); g_time = g_time + 1000; T_press("UD", -1); eq(SEL(), "Folder Mod   (FS25_Folder)", "third row selected")
    T_type("alice"); eq(LIST(), "Alpha", "WIN-031 author"); eq(SEL(), "Alpha   (FS25_A)", "WIN-031 a new search selects the first row")
    T_press("MENU_BACK"); T_type("FS25_D"); eq(LIST(), "Twin,twin", "WIN-031 mod name, case ignored")
    T_press("MENU_BACK"); T_type("2.0"); eq(LIST(), "Alpha,Big Map", "WIN-031 version (1.2.0.0 and 2.0)")
    T_press("MENU_BACK"); T_type("TWIN"); eq(LIST(), "Twin,twin", "WIN-031 title, case ignored")
    T_press("MENU_BACK"); T_type("_a.ZIP"); eq(LIST(), "Alpha", "WIN-031 the file name (FS25_A.zip), case ignored")
    T_press("MENU_BACK"); T_type("folder/"); eq(LIST(), "Folder Mod", "WIN-031 a folder's file name (FS25_Folder/)")
    """)


@test
def search_box():
    g = Game()
    g.run(HELP + r"""
    OPEN(); ok(T_has("Type to search..."), "WIN-032 the hint"); eq(T_red(T_find("Type to search...").color), 0.5, "WIN-032 dim")
    g_time = 2000; T_type("ab"); T_draw(); ok(T_has("ab_"), "WIN-032 with the cursor"); ok(not T_has("Type to search..."), "WIN-032 no hint")
    g_time = 2500; T_draw(); ok(T_has("ab") and not T_has("ab_"), "WIN-032 the cursor blinks every 500 ms")
    g_time = 3000; T_draw(); ok(T_has("ab_"), "WIN-032 back")
    local long = "abcdefghijklmnopqrstuvwxyz0123456789ABCD"
    T_press("MENU_BACK"); T_type(long); g_time = 4000; T_draw()
    ok(T_has(long:sub(-37) .. "_"), "WIN-032 a long search shows its end")
    ok(not T_has(long:sub(-38) .. "_"), "WIN-032 as much as fits")
    """)


@test
def empty_list_messages():
    g = Game(setup=FIRST + "T.all = {T.active[1]}", files=FILES)
    g.run(HELP + r"""
    OPEN(); T_type("zzz"); T_draw(); ok(T_has("No mod matches the search. Backspace or Esc clears it."), "WIN-033 no match")
    eq(SEL(), "", "WIN-080 no details for an empty list")
    T_press("MENU_BACK"); T_press("LR", -1); eq(TAB(), 4, "changes tab"); T_draw()
    ok(T_has("First time here: the mod list is saved now. From the next load on, this tab shows what was updated, added or removed."), "WIN-033 first visit")
    T_press("LR", -1); eq(TAB(), 3, "not used tab"); T_draw(); ok(T_has("Nothing here."), "WIN-033 nothing here")
    T_press("LR", -1); T_type("zzz"); T_press("LR", 1); T_draw()
    ok(T_has("No mod matches the search. Backspace or Esc clears it."), "WIN-033 the search wins on the not used tab")
    """)
    g.reload()
    g.run(HELP + r"""OPEN(); T_press("LR", -1); T_draw()
        ok(T_has("No mods changed since the last time you played here."), "WIN-033 no changes")""")


# ---------------------------------------------------------------- sort
SORT_WORLD = r"""T.active = {
    T_mod("FS25_M4", {title = "Delta", author = "amy"}), T_mod("FS25_M2", {title = "alpha", author = "Amy"}),
    T_mod("FS25_M1", {title = "Charlie", author = "zed"}), T_mod("FS25_M5", {title = "Echo", author = "carl"}),
    T_mod("FS25_M3", {title = "Bravo", author = NONE})}
g_storeManager.items = {{customEnvironment = "FS25_M1", name = "x"}, {customEnvironment = "FS25_M2", name = "x"},
    {customEnvironment = "FS25_M4", name = "x"}, {customEnvironment = "FS25_M5", name = "x"}}
g_currentMission.vehicleSystem.vehicles = {T_obj("FS25_M1", 1), T_obj("FS25_M1", 1), T_obj("FS25_M4", 1), T_obj("FS25_M4", 1),
    T_obj("FS25_M4", 1), T_obj("FS25_M4", 1), T_obj("FS25_M4", 1), T_obj("FS25_M5", 1)}
g_currentMission.missionInfo.customEnvironment = "FS25_M5"
"""


@test
def sort_button():
    g = second()
    g.run(r"""
    for i = 1, 90 do T_frame(100) end
    OPEN(); T_press("LR", 1); eq(TAB(), 1, "active tab")
    g_time = g_time + 1000; T_press("UD", -1); eq(SEL(), "Big Map   (FS25_Map)", "second row")
    local labels = {"SORT: NAME", "SORT: IN GAME", "SORT: AUTHOR", "SORT: FILE", "SORT: LOAD ORDER", "SORT: NAME"}
    for i = 1, #labels - 1 do
        T_draw(); T_click(labels[i]); T_draw(); ok(T_has(labels[i + 1]), "WIN-040 " .. labels[i] .. " -> " .. labels[i + 1])
        local first = ModRevealDisplay.getList()[1]
        eq(SEL(), first.title .. "   (" .. first.modName .. ")", "WIN-040 a new sort selects the first row")
        g_time = g_time + 1000; T_press("UD", -1); ok(SEL() ~= first.title .. "   (" .. first.modName .. ")", "moved down")
    end
    T_press("LR", -1); T_draw(); ok(not T_starting("SORT:"), "WIN-040 no SORT button on the Changes tab")
    """)


@test
def sort_orders():
    g = Game(setup=SORT_WORLD)
    g.run(HELP + r"""
    eq(LIST(), "alpha,Bravo,Charlie,Delta,Echo", "WIN-041 NAME")
    ModRevealDisplay.cycleSort(); eq(LIST(), "alpha,Bravo,Charlie,Delta,Echo", "WIN-041 IN GAME before counting: all last, by title")
    ModReveal.computeUsage(); ModRevealDisplay.setSearch("")
    eq(LIST(), "alpha,Charlie,Delta,Bravo,Echo", "WIN-041 IN GAME: least first; no store items and nothing, and the map, last")
    ModRevealDisplay.cycleSort(); eq(LIST(), "alpha,Delta,Echo,Charlie,Bravo", "WIN-041 AUTHOR: case ignored, ties by title, none last")
    table.insert(ModReveal.mods, ModReveal.newEntry({modName = "FS25_M6", title = "Foxtrot", author = "\195\156ber"}, true))
    ModRevealDisplay.setSearch("")
    eq(LIST(), "alpha,Delta,Echo,Charlie,Foxtrot,Bravo", "WIN-041 AUTHOR: no author last, after an author beyond ASCII")
    table.remove(ModReveal.mods); ModRevealDisplay.setSearch("")
    ModRevealDisplay.cycleSort(); eq(LIST(), "Charlie,alpha,Bravo,Delta,Echo", "WIN-041 FILE")
    ModRevealDisplay.cycleSort(); eq(LIST(), "Delta,alpha,Charlie,Echo,Bravo", "WIN-041 LOAD ORDER")
    ModRevealDisplay.cycleSort(); eq(LIST(), "alpha,Bravo,Charlie,Delta,Echo", "WIN-040 back to NAME")
    """)
    g = second()
    g.run(r"""
    OPEN(); eq(TAB(), 4, "changes tab")
    local order = LIST()
    ModRevealDisplay.cycleSort(); ModRevealDisplay.cycleSort(); eq(LIST(), order, "WIN-040 the Changes tab keeps the change order")
    eq(order, "Brand New,Alpha,Big Map,Gone Soon", "WIN-040 CHG-024 the change order")
    """)


@test
def click_nothing_in_game():
    g = second()
    g.run(r"""
    OPEN(); T_press("LR", -1); T_press("LR", -1); eq(TAB(), 2, "DLC tab")
    T_draw(); local t = T_find("1 with nothing in game"); ok(t ~= nil, "WIN-061 the count is drawn"); eq(T_red(t.color), 0.93, "WIN-061 orange")
    T_click("1 with nothing in game")
    eq(TAB(), 1, "WIN-042 the active mods"); T_draw(); ok(T_has("SORT: IN GAME"), "WIN-042 sorted by IN GAME")
    eq(SEL(), "Idle Shop   (FS25_Idle)", "WIN-042 first row selected: the mod with nothing in game")
    """)


# ---------------------------------------------------------------- selection
@test
def up_down_and_hold():
    g = Game(setup=MANY)
    g.run(HELP + r"""
    OPEN(); eq(SEL(), "Mod 01   (FS25_M01)", "first row")
    T_press("UD", 1); eq(SEL(), "Mod 01   (FS25_M01)", "WIN-050 stops at the first row")
    g_time = g_time + 1000; T_press("UD", 0.4); eq(SEL(), "Mod 01   (FS25_M01)", "WIN-050 only past half way")
    g_time = g_time + 1000
    local start = g_time
    local function hold(frames)
        for i = 1, frames do g_time = g_time + 16; T_press("UD", -1); T_listener():update(16) end
    end
    hold(1); eq(SEL(), "Mod 02   (FS25_M02)", "WIN-050 one row on press")
    hold(21); eq(SEL(), "Mod 02   (FS25_M02)", "WIN-050 no repeat before 350 ms")
    hold(1); eq(SEL(), "Mod 03   (FS25_M03)", "WIN-050 repeats after 350 ms")
    hold(3); eq(SEL(), "Mod 04   (FS25_M04)", "WIN-050 then every 45 ms (48 ms frames)")
    hold(3); eq(SEL(), "Mod 05   (FS25_M05)", "WIN-050 every 45 ms")
    T_press("UD", 1); eq(SEL(), "Mod 04   (FS25_M04)", "WIN-050 the other way at once")
    T_press("UD", 0); for i = 1, 30 do T_frame(16) end; eq(SEL(), "Mod 04   (FS25_M04)", "WIN-050 released: no more steps")
    hold(1); eq(SEL(), "Mod 05   (FS25_M05)", "press again")
    for i = 1, 40 do T_frame(16) end
    local after = SEL()
    for i = 1, 40 do T_frame(16) end
    eq(SEL(), after, "WIN-050 no event for 150 ms: released")
    ok(after ~= "Mod 30   (FS25_M30)", "not run to the end")
    g_time = g_time + 1000; hold(200); eq(SEL(), "Mod 30   (FS25_M30)", "WIN-050 stops at the last row")
    """)


@test
def wheel_and_click_select():
    g = Game(setup=MANY)
    g.run(HELP + r"""
    OPEN()
    T_listener():mouseEvent(0.5, 0.5, true, false, Input.MOUSE_BUTTON_WHEEL_DOWN); eq(SEL(), "Mod 04   (FS25_M04)", "WIN-051 wheel down 3 rows")
    T_listener():mouseEvent(0.5, 0.5, false, true, Input.MOUSE_BUTTON_WHEEL_DOWN); eq(SEL(), "Mod 04   (FS25_M04)", "WIN-051 only on down")
    T_listener():mouseEvent(0.5, 0.5, true, false, Input.MOUSE_BUTTON_WHEEL_UP); eq(SEL(), "Mod 01   (FS25_M01)", "WIN-051 wheel up 3 rows")
    T_listener():mouseEvent(0.5, 0.5, true, false, Input.MOUSE_BUTTON_WHEEL_UP); eq(SEL(), "Mod 01   (FS25_M01)", "WIN-051 stops at the top")
    T_draw(); T_click("Mod 07"); eq(SEL(), "Mod 07   (FS25_M07)", "WIN-051 WIN-092 a click on a row selects it")
    T_click("Mod 09", Input.MOUSE_BUTTON_RIGHT); eq(SEL(), "Mod 07   (FS25_M07)", "WIN-092 not with the right button")
    local t = T_find("Mod 09"); T_listener():mouseEvent(t.x + 2 / 1920, t.y + 2 / 1080, false, true, Input.MOUSE_BUTTON_LEFT)
    eq(SEL(), "Mod 07   (FS25_M07)", "WIN-092 releasing the button does nothing")
    T_listener():mouseEvent(0.01, 0.01, true, false, Input.MOUSE_BUTTON_LEFT); eq(SEL(), "Mod 07   (FS25_M07)", "WIN-092 a click elsewhere")
    T_draw(); local tab = T_find("DLC (0)"); CLOSE()
    T_listener():mouseEvent(tab.x, tab.y + 2 / 1080, true, false, Input.MOUSE_BUTTON_LEFT)
    T_listener():mouseEvent(0.5, 0.5, true, false, Input.MOUSE_BUTTON_WHEEL_DOWN)
    OPEN(); eq(TAB(), 1, "WIN-092 clicks while closed do nothing"); eq(SEL(), "Mod 07   (FS25_M07)", "WIN-092 the wheel while closed does nothing")
    T_draw(); tab = T_find("DLC (0)"); CLOSE(); g_time = g_time + 1000; T_console("modRevealShow")
    ok(ModRevealDisplay.isOpen(), "open again, not drawn yet")
    T_listener():mouseEvent(tab.x, tab.y + 2 / 1080, true, false, Input.MOUSE_BUTTON_LEFT)
    eq(TAB(), 1, "WIN-092 a click after reopening, before the next draw, hits no old place")
    T_draw(); T_listener():mouseEvent(tab.x, tab.y + 2 / 1080, true, false, Input.MOUSE_BUTTON_LEFT)
    eq(TAB(), 2, "WIN-092 after the draw the click works")
    """)


@test
def seventeen_rows_and_scrolling():
    g = Game(setup=MANY)
    g.run(HELP + r"""
    local function numbers()
        T_draw()
        local out = {}
        for _, t in ipairs(T.texts) do
            if t.size == 17 / 1080 and math.abs(t.x - (165 + 48) / 1920) < 1e-9 and t.text ~= "#" then table.insert(out, t.text) end
        end
        return table.concat(out, ",")
    end
    local function bars()
        local n = 0
        for _, r in ipairs(T.rects) do if math.abs(r.w - 4 / 1920) < 1e-9 and math.abs(r.x - 1759 / 1920) < 1e-9 then n = n + 1 end end
        return n
    end
    OPEN()
    eq(numbers(), "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17", "WIN-052 17 rows at a time")
    eq(bars(), 2, "WIN-052 a scroll bar and its thumb")
    for i = 1, 19 do g_time = g_time + 1000; T_press("UD", -1) end
    eq(SEL(), "Mod 20   (FS25_M20)", "row 20")
    eq(numbers(), "4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20", "WIN-052 scrolled to keep the selection in view")
    for i = 1, 17 do g_time = g_time + 1000; T_press("UD", 1) end
    eq(numbers(), "3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19", "WIN-052 scrolled up to the selection")
    T_type("Mod 0"); eq(numbers(), "1,2,3,4,5,6,7,8,9", "a short list"); eq(bars(), 0, "WIN-052 no scroll bar when every row fits")
    """)


# ---------------------------------------------------------------- header, summary, list
@test
def header_and_summary():
    g = Game(setup=FIRST, files=FILES)
    g.run(HELP + r"""
    OPEN()
    ok(T_has("MOD REVEAL"), "WIN-060 title")
    ok(T_has("Riverbend Springs   |   Single player   |   FS25 1.5.0.1"), "WIN-060 map, mode and game version")
    local line = T_find("7 mods + 1 DLC active   |   Script mods: 1   |   Maps: 1   |   Store items: 3")
    ok(line ~= nil, "WIN-061 the summary line"); eq(T_red(line.color), 0.5, "WIN-061 dim")
    eq(T_red(T_find("1 not for multiplayer").color), 0.86, "WIN-061 not for multiplayer in red")
    eq(T_red(T_find("1 unzipped").color), 0.93, "WIN-061 unzipped in orange")
    eq(T_red(T_find("2 possible duplicates").color), 0.86, "WIN-061 duplicates in red")
    eq(T_red(T_find("1 with nothing in game").color), 0.93, "WIN-061 nothing in game in orange")
    ModReveal.usageReady = false; T_draw(); ok(not T_has("1 with nothing in game"), "WIN-061 nothing in game only once counted")
    """)
    g = Game(setup='T.active = {T_mod("FS25_A")}', files=mod_files("FS25_A", multiplayer=True))
    g.run(HELP + r"""OPEN()
        ok(not T_starting("0 ") and not T_find("1 unzipped"), "WIN-061 no warnings when there are none")
        ok(T_has("1 mods + 0 DLC active   |   Script mods: 0   |   Maps: 0   |   Store items: 0"), "WIN-061 the summary")""")


@test
def list_columns_and_rows():
    g = second()
    g.run(r"""
    for i = 1, 90 do T_frame(100) end
    OPEN(); T_press("LR", 1)
    for _, h in ipairs({"#", "Mod", "Info", "In game", "Version", "Author", "File"}) do ok(T_has(h), "WIN-070 column " .. h) end
    eq(CELL("Alpha", 48).text, "1", "WIN-070 the row's number")
    eq(CELL("Alpha", 880).text, "1.2.0.0 > 1.3.0.0", "WIN-070 version"); eq(CELL("Alpha", 1070).text, "Alice", "WIN-070 author")
    eq(CELL("Alpha", 1265).text, "FS25_A.zip", "WIN-070 file"); eq(CELL("Alpha", 740).text, "3 (2 yours)", "WIN-070 in game")
    eq(T_find("Alpha").bold, true, "WIN-070 the selected title is bold"); eq(T_find("Big Map").bold, false, "WIN-070 others aren't")
    T_press("LR", 1); T_press("LR", 1); eq(TAB(), 3, "not used")
    eq(CELL("Unused Mod", 740), nil, "WIN-070 no in-game text for a mod that isn't active")
    eq(CELL("Unused Mod", 1070).text, "Someone", "author of the not used mod")
    T_press("LR", 1); eq(CELL("Gone Soon", 740), nil, "WIN-070 none for a removed mod"); eq(CELL("Alpha", 740).text, "3 (2 yours)", "WIN-070 an active changed mod")
    T_press("LR", 1); ModReveal.usageReady = false; eq(CELL("Alpha", 740), nil, "WIN-070 none before the first count")
    """)
    g = Game(setup='T.active = {T_mod("FS25_X", {version = NONE, author = NONE})}')
    g.run(HELP + 'OPEN(); eq(CELL("FS25_X", 880).text, "-", "WIN-070 WIN-072 - for no version"); eq(CELL("FS25_X", 1070).text, "-", "WIN-070 - for no author")')


@test
def long_texts_cut():
    title = "A" * 70
    g = Game(setup='T.active = {T_mod("FS25_L", {title = "%s"}), T_mod("FS25_S", {title = "Short"})}' % title)
    g.run(HELP + r"""
    OPEN()
    ok(T_has("%s..."), "WIN-071 cut to the column with ...")
    ok(T_has("Short"), "WIN-071 a short text stays")
    local t = T_find("%s...")
    ok(getTextWidth(t.size, t.text) * 1920 <= 410, "WIN-071 fits the column")
    ok(getTextWidth(t.size, "A" .. t.text) * 1920 > 410, "WIN-071 as much as fits")
    """ % (title[:48], title[:48]))


@test
def version_and_in_game_colors():
    g = second()
    g.run(r"""
    for i = 1, 90 do T_frame(100) end
    OPEN(); T_press("LR", 1)
    eq(T_red(CELL("Alpha", 880).color), 0.55, "WIN-072 updated: green")
    eq(CELL("Big Map", 880).text, "2.0 > 1.9", "WIN-072 older"); eq(T_red(CELL("Big Map", 880).color), 0.93, "WIN-072 older: orange")
    eq(CELL("Folder Mod", 880).text, "0.1", "WIN-072 the version"); eq(T_red(CELL("Folder Mod", 880).color), 0.91, "WIN-072 straw")
    local idle = CELL("Idle Shop", 740)
    eq(idle.text, "0", "idle in game"); eq(T_red(idle.color), 0.93, "WIN-073 orange"); eq(idle.bold, true, "WIN-073 bold")
    eq(T_red(CELL("Alpha", 740).color), 0.96, "WIN-073 something in game: cream"); eq(CELL("Alpha", 740).bold, false, "WIN-073 not bold")
    eq(CELL("Big Map", 740).text, "-", "nothing"); eq(T_red(CELL("Big Map", 740).color), 0.5, "WIN-073 dim otherwise")
    """)


TAG_FILES = {**mod_files("FS25_Many", multiplayer=False, scripts=1, is_map=True, zipped=False),
             **mod_files("FS25_Many2", multiplayer=True),
             **mod_files("FS25_Idle", multiplayer=True, store=1),
             **mod_files("pdlc_nomp", multiplayer=False, is_map=True), "/mods/FS25_U.zip": "<zip>"}
TAG_FIRST = r"""T.active = {T_mod("FS25_Idle", {title = "Idle", version = "1", fileHash = "a"}),
    T_mod("FS25_Many2", {title = "Many"}), T_mod("FS25_Gone", {title = "Gone"}), T_mod("pdlc_gone", {title = "Gone DLC"}),
    T_mod("pdlc_nomp", {title = "No MP DLC"})}
g_storeManager.items = {{customEnvironment = "FS25_Idle", name = "Silo"}}"""
TAG_SECOND = r"""T.active = {T_mod("FS25_Idle", {title = "Idle", version = "1", fileHash = "b"}),
    T_mod("FS25_Many", {title = "Many"}), T_mod("FS25_Many2", {title = "Many"}), T_mod("pdlc_nomp", {title = "No MP DLC"})}
T.all = {T_mod("FS25_U", {title = "Unused", isMultiplayerSupported = false})}"""


@test
def tags_in_order_and_colors():
    g = Game(setup=TAG_FIRST, files=TAG_FILES)
    g.reload(TAG_SECOND)
    g.run(HELP + r"""
    for i = 1, 90 do T_frame(100) end
    OPEN(); T_press("LR", 1); eq(TAB(), 1, "active")
    eq(TAGS("Idle"), "NOTHING IN GAME,NEW FILE", "WIN-074 nothing in game first, then the change")
    -- FS25_Many: NEW, MAP, SCRIPT, NO MP, FOLDER, DUPLICATE?: DUPLICATE? doesn't fit in the Info column any more
    local rows = T_findAll("Many")
    local tags = {}
    for _, t in ipairs(T.texts) do if t.size == 14 / 1080 and math.abs(t.y - rows[1].y) < 20 / 1080 then table.insert(tags, t.text) end end
    eq(table.concat(tags, ","), "NEW,MAP,SCRIPT,NO MP,FOLDER", "WIN-074 tag order, only as many as fit")
    tags = {}
    for _, t in ipairs(T.texts) do if t.size == 14 / 1080 and math.abs(t.y - rows[2].y) < 20 / 1080 then table.insert(tags, t.text) end end
    eq(table.concat(tags, ","), "DUPLICATE?", "WIN-074 the duplicate")
    eq(T_tagColor("NOTHING IN GAME"), 0.93, "WIN-075 nothing in game orange"); eq(T_tagColor("NEW FILE"), 0.91, "WIN-075 new file straw")
    eq(T_tagColor("NEW"), 0.55, "WIN-075 new green"); eq(T_tagColor("MAP"), 0.85, "WIN-075 map gold"); eq(T_tagColor("SCRIPT"), 0.5, "WIN-075 script sage")
    eq(T_tagColor("DUPLICATE?"), 0.86, "WIN-075 duplicate red")
    T_press("LR", 1); eq(TAB(), 2, "DLC tab"); eq(TAGS("No MP DLC"), "MAP", "WIN-074 no DLC tag on the DLC tab, no NO MP for a DLC")
    T_press("LR", 1); eq(TAB(), 3, "not used"); eq(TAGS("Unused"), "", "WIN-074 no NO MP for a mod that isn't active")
    T_press("LR", 1); eq(TAB(), 4, "changes")
    eq(TAGS("Gone DLC"), "REMOVED,DLC", "WIN-074 the change, then DLC"); eq(T_tagColor("REMOVED"), 0.86, "WIN-075 removed red")
    eq(T_tagColor("DLC"), 0.91, "WIN-075 DLC straw")
    ModReveal.usageReady = false; eq(TAGS("Idle"), "NEW FILE", "WIN-074 no NOTHING IN GAME before counting")
    """)
    g = Game(setup=r"""T.active = {T_mod("FS25_Many2", {title = "Many2"}), T_mod("FS25_F", {title = "Folder"}),
        T_mod("FS25_N", {title = "NoMP"}), T_mod("FS25_O", {title = "Old", version = "2"}), T_mod("FS25_P", {title = "Up", version = "1"})}""",
             files={**mod_files("FS25_Many2", multiplayer=True), **mod_files("FS25_F", multiplayer=True, zipped=False),
                    **mod_files("FS25_N", multiplayer=False), **mod_files("FS25_O", multiplayer=True), **mod_files("FS25_P", multiplayer=True)})
    g.reload(r"""T.active[4] = T_mod("FS25_O", {title = "Old", version = "1"}); T.active[5] = T_mod("FS25_P", {title = "Up", version = "2"})""")
    g.run(HELP + r"""OPEN(); T_press("LR", 1)
        eq(TAGS("Folder"), "FOLDER", "WIN-074 folder"); eq(T_tagColor("FOLDER"), 0.93, "WIN-075 folder orange")
        eq(TAGS("NoMP"), "NO MP", "WIN-074 no MP"); eq(T_tagColor("NO MP"), 0.86, "WIN-075 no MP red")
        eq(TAGS("Old"), "OLDER", "WIN-074 older"); eq(T_tagColor("OLDER"), 0.93, "WIN-075 older orange")
        eq(TAGS("Up"), "UPDATED", "WIN-074 updated"); eq(T_tagColor("UPDATED"), 0.55, "WIN-075 updated green")""")


# ---------------------------------------------------------------- details
DETAIL_FILES = {**FILES, **mod_files("FS25_A", multiplayer=True, scripts=2, store=1, desc_version=116, deps=("FS25_X", "FS25_Y")),
                **mod_files("FS25_Spec", multiplayer=True, specs=2, store=1),
                **mod_files("FS25_B", multiplayer=True, store=10)}


def details_game():
    g = Game(setup=FIRST + r"""table.insert(T.active, T_mod("FS25_Spec", {title = "Spec Mod", description = "<b>Long</b> " .. string.rep("words ", 60)}))
        table.insert(T.active, T_mod("FS25_B", {title = "Busy"}))
        for i = 1, 10 do table.insert(g_storeManager.items, {customEnvironment = "FS25_B", name = "Item " .. i}) end
        table.insert(g_storeManager.items, {customEnvironment = "FS25_Spec", name = "Spec item"})
        g_currentMission.placeableSystem.placeables = {T_obj("FS25_B", 1), T_obj("FS25_B", 2)}
        g_currentMission.handToolSystem.handTools = {T_obj("FS25_B", 2)}
        g_currentMission.missionInfo.customEnvironment = "FS25_Map" """, files=DETAIL_FILES)
    g.reload(SECOND + r"""table.insert(T.active, T_mod("FS25_Spec", {title = "Spec Mod", description = "<b>Long</b> " .. string.rep("words ", 60)}))
        table.insert(T.active, T_mod("FS25_B", {title = "Busy"}))
        T.all = {T.active[1], T_mod('FS25_U', {title = 'Unused Mod', version = '9', isMultiplayerSupported = false})}""")
    g.run(HELP + 'for i = 1, 90 do T_frame(100) end; OPEN(); T_press("LR", 1)')
    return g


def detail_lines():
    return r"""
    local function D(title)
        local list = ModRevealDisplay.getList()
        for i = 1, #list do g_time = g_time + 1000; T_press("UD", 1) end      -- to the top
        for i = 1, #list do
            T_draw()
            local s = SEL()
            if s == title or s:sub(1, #title + 3) == title .. "   " then break end
            g_time = g_time + 1000; T_press("UD", -1)
        end
        T_draw()
        local out = {}
        for _, t in ipairs(T.texts) do if math.abs(t.x - 177 / 1920) < 1e-9 then table.insert(out, t) end end
        return out
    end
    """


@test
def details_panel():
    g = details_game()
    g.run(detail_lines() + r"""
    local d = D("Alpha")
    eq(d[1].text, "Alpha   (FS25_A)", "WIN-080 title with the mod name"); eq(T_red(d[1].color), 0.85, "WIN-080 in gold"); eq(d[1].bold, true, "WIN-080 bold")
    eq(d[2].text, "Version: 1.3.0.0     Author: Alice     File: FS25_A.zip     Hash: hb", "WIN-080 version, author, file, hash")
    eq(d[3].text, "Script files: 2, Store items: 1     Multiplayer: yes     descVersion 116     Updated 1.2.0.0 > 1.3.0.0", "WIN-080 kind line")
    eq(d[5].text, "Needs: FS25_X, FS25_Y", "WIN-081 dependencies"); eq(T_red(d[5].color), 0.93, "WIN-081 orange")
    d = D("Big Map")
    eq(d[2].text, "Version: 1.9     Author: Bob     File: FS25_Map.zip", "WIN-080 no hash when unknown")
    eq(d[3].text, "Map     Multiplayer: no     Older version 2.0 > 1.9", "WIN-080 map, multiplayer no")
    eq(d[5].text, "This mod says it doesn't support multiplayer.", "WIN-081 not for multiplayer")
    d = D("Folder Mod"); eq(d[#d].text, "Unzipped folder: multiplayer only accepts zipped mods.", "WIN-081 folder")
    d = D("Twin"); eq(d[#d].text, "Another active mod has the same name: maybe the same mod twice?", "WIN-081 duplicate")
    d = D("Spec Mod")
    eq(d[3].text, "Specializations: 2, Store items: 1     Multiplayer: yes", "WIN-080 specializations")
    local last = d[#d]
    eq(last.size, 16 / 1080, "WIN-081 the description last"); eq(T_red(last.color), 0.5, "WIN-081 dim")
    eq(last.text:sub(1, 16), "Long words words", "WIN-081 the description, tags removed"); eq(last.text:sub(-3), "...", "WIN-081 WIN-071 its start")
    d = D("Brand New"); eq(d[1].text, "Brand New   (FS25_New)", "title")
    eq(d[3].text, "New since last time", "WIN-080 no kind, multiplayer unknown: only the change")
    T_press("LR", 1); d = D("Some DLC"); eq(d[3].text, "DLC     Multiplayer: no", "WIN-080 DLC kind, no NO MP warning")
    eq(#d, 4, "WIN-081 no warning line for a DLC")
    T_press("LR", 1); d = D("Unused Mod"); eq(d[3].text, "Multiplayer: no     Installed, not used here", "WIN-080 not used")
    eq(#d, 3, "WIN-081 WIN-083 no usage line and no warnings for a mod that isn't active")
    T_press("LR", 1); d = D("Gone Soon"); eq(d[3].text, "No longer used", "WIN-080 a removed mod: its change text only")
    """)


@test
def usage_line():
    g = details_game()
    g.run(detail_lines() + r"""
    local function U(title) local d = D(title); return d[4] end
    local u = U("Alpha")
    eq(u.text, "In this savegame: vehicles / pallets: 3 (2 yours)     Shop items (1): Tractor", "WIN-082 WIN-083 something in game")
    eq(T_red(u.color), 0.55, "WIN-082 green")
    u = U("Busy")
    eq(u.text, "In this savegame: buildings: 2 (1 yours), hand tools: 1     Shop items (10): Item 1, Item 2, Item 3, Item 4, Item 5, Item 6, Item 7, Item 8, ...",
       "WIN-082 WIN-083 buildings and hand tools, more items than names")
    u = U("Big Map"); eq(u.text, "The map you are playing on.", "WIN-082 the map"); eq(T_red(u.color), 0.55, "WIN-082 green")
    local map = nil; for _, e in ipairs(ModReveal.mods) do if e.modName == "FS25_Map" then map = e end end
    table.insert(g_storeManager.items, {customEnvironment = "FS25_Map", name = "Map shed"})
    ModReveal.computeUsage(); eq(map.usage.storeItems, 1, "the map has a store item")
    u = U("Big Map"); eq(u.text, "The map you are playing on.     Shop items (1): Map shed", "WIN-083 the map being played lists its shop items")
    eq(T_red(u.color), 0.55, "WIN-082 WIN-083 the map's line stays green")
    table.remove(g_storeManager.items); ModReveal.computeUsage()
    u = U("Idle Shop"); eq(u.text, "Nothing from this mod is in this savegame: it could be removed.     Shop items (2): Silo, Shed", "WIN-082 nothing in game")
    eq(T_red(u.color), 0.93, "WIN-082 orange")
    u = U("Spec Mod"); eq(u.text, "Nothing from this mod is in this savegame.     Shop items (1): Spec item", "WIN-082 nothing, not removable (specializations)")
    eq(T_red(u.color), 0.5, "WIN-082 dim")
    u = U("Folder Mod"); eq(u.text, "Adds no shop items (scripts, fill types or settings only).", "WIN-082 no shop items"); eq(T_red(u.color), 0.5, "WIN-082 dim")
    ModReveal.usageReady = false
    u = U("Alpha"); eq(u.text, "Counting what is in the savegame...", "WIN-082 before the first count"); eq(T_red(u.color), 0.5, "WIN-082 dim")
    """)
    g = Game(setup=FIRST + "g_currentMission.getFarmId = nil", files=DETAIL_FILES)
    g.run(HELP + detail_lines() + r"""OPEN(); local d = D("Alpha")
        eq(d[4].text, "In this savegame: vehicles / pallets: 3     Shop items (1): Tractor", "WIN-082 no yours without the player's farm")""")


# ---------------------------------------------------------------- keys and saving
@test
def save_list():
    g = Game(setup=FIRST, files=FILES)
    g.run(HELP + r"""
    OPEN(); local before = WRITES()
    T_click("SAVE LIST"); eq(WRITES(), before + 2, "WIN-090 ModList.txt and ModList.csv written")
    T_draw(); local s = T_find("Saved: /profile/modSettings/FS25_ModReveal/ModList.txt")
    ok(s ~= nil, "WIN-090 the status"); eq(T_red(s.color), 0.91, "WIN-090 straw"); eq(s.align, RenderText.ALIGN_RIGHT, "WIN-090 at the right")
    for i = 1, 59 do T_frame(100) end; T_frame(99); T_draw(); ok(T_has("Saved: /profile/modSettings/FS25_ModReveal/ModList.txt"), "WIN-090 still there")
    T_frame(1); T_draw(); ok(not T_starting("Saved:"), "WIN-090 gone after 6 seconds")
    """)
    g.fail.add(OUT + "ModList.txt")
    g.run(r"""T_click("SAVE LIST"); T_draw(); ok(T_has("Could not write to /profile/modSettings/FS25_ModReveal/"), "WIN-090 failure")""")


@test
def key_hints():
    g = Game()
    g.run(HELP + r"""
    OPEN()
    for _, text in ipairs({"ESC", "Close", "LEFT / RIGHT", "Tab", "UP / DOWN", "Select", "A-Z", "Search"}) do ok(T_has(text), "WIN-091 " .. text) end
    ok(T_find("ESC").x < T_find("Close").x and T_find("Close").x < T_find("LEFT / RIGHT").x and T_find("Select").x < T_find("A-Z").x, "WIN-091 in this order")
    """)


@test
def dedicated_server_ignores_keys():
    g = Game(setup="g_dedicatedServer = {}")
    g.run(HELP + r"""
    T_key(0, Input.KEY_i, Input.MOD_LALT, true)
    ok(not ModRevealDisplay.isOpen(), "WIN-093 Left Alt + I does nothing on a dedicated server")
    ModRevealDisplay.open("test"); T_type("abc"); eq(SEARCH(), "", "WIN-093 no typing on a dedicated server")
    """)
