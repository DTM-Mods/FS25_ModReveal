"""modDesc.xml, the texts, the key binding and the game functions the mod hooks (docs/specs/package.md)."""
import re

from harness import (MOD_DESC, SCRIPTS, TEXTS_DE, TEXTS_EN, Game, check, read_script, test)


@test
def moddesc_declares_the_mod():
    check(MOD_DESC.findtext("title/en") == "Mod Reveal", "MOD-010 title")
    check(MOD_DESC.findtext("author") == "DTM Mods, Fennell", "MOD-010 author")
    check(MOD_DESC.get("descVersion") == "116", "MOD-010 descVersion")
    check(MOD_DESC.find("multiplayer").get("supported") == "true", "MOD-010 multiplayer supported")
    check(MOD_DESC.findtext("iconFilename") == "icon_ModReveal.dds", "MOD-010 icon")
    check(MOD_DESC.find("l10n").get("filenamePrefix") == "translations/l10n", "MOD-010 l10n prefix")
    for lang in ("en", "de"):
        check(len((MOD_DESC.findtext("description/" + lang) or "").strip()) > 200, "MOD-010 description in " + lang)


@test
def scripts_load_in_order_with_one_listener():
    check(SCRIPTS == ["scripts/ModRevealDisplay.lua", "scripts/ModReveal.lua"], "MOD-011 script order: %s" % SCRIPTS)
    g = Game(load_map=False)
    g.run(r"""
    eq(#T.listeners, 1, "MOD-011 one mod event listener")
    eq(T.listeners[1], ModReveal, "MOD-011 the listener is ModReveal")
    for _, name in ipairs({"loadMap", "deleteMap", "update", "draw", "mouseEvent", "keyEvent"}) do
        eq(type(ModReveal[name]), "function", "MOD-011 listener function " .. name)
    end
    """)


@test
def one_action_with_its_binding():
    actions = [a.get("name") for a in MOD_DESC.iter("action")]
    check(actions == ["MR_TOGGLE"], "MOD-012 actions: %s" % actions)
    bindings = [(b.get("device"), b.get("input")) for b in MOD_DESC.iter("binding")]
    check(bindings == [("KB_MOUSE_DEFAULT", "KEY_lalt KEY_i")], "MOD-012 only the keyboard default Left Alt + I: %s" % bindings)
    check(TEXTS_EN.get("input_MR_TOGGLE") == "Mod Reveal: mod list", "MOD-012 English action name")
    check(TEXTS_DE.get("input_MR_TOGGLE") == "Mod Reveal: Modliste", "MOD-012 German action name")
    src = "".join(read_script(s) for s in SCRIPTS)
    used = set(re.findall(r"InputAction\.(MR_\w+)", src))
    check(used == {"MR_TOGGLE"}, "MOD-012 the scripts use only MR_TOGGLE: %s" % used)


@test
def every_text_used_exists():
    src = "".join(read_script(s) for s in SCRIPTS)
    used = set(re.findall(r'"(mr_\w+)"', src))
    # the texts the scripts build: "mr_sort_" .. SORTS[i] and "mr_chip_" .. <kind>
    sorts = re.findall(r'"(\w+)"', re.search(r"local SORTS = \{([^}]*)\}", src).group(1))
    chips = re.findall(r"^\s+(\w+) = COLOR\.\w+", re.search(r"local CHIP = \{(.*?)\n\}", src, re.S).group(1), re.M)
    check(sorts == ["name", "ingame", "author", "file", "load"], "WIN-040 sorts: %s" % sorts)
    check(len(chips) == 12, "chip kinds: %s" % chips)
    built = {"mr_sort_" + s for s in sorts} | {"mr_chip_" + c for c in chips}
    used = {k for k in used if k not in ("mr_sort_", "mr_chip_")} | built
    missing = sorted(k for k in used if k not in TEXTS_EN)
    check(not missing, "MOD-020 texts missing in l10n_en.xml: %s" % missing)
    check(len(used) >= 80, "MOD-020 texts found in the scripts: %d" % len(used))
    for action in [a.get("name") for a in MOD_DESC.iter("action")]:
        check("input_" + action in TEXTS_EN, "MOD-020 input_%s" % action)


@test
def german_texts_match_english():
    check(set(TEXTS_DE) == set(TEXTS_EN), "MOD-021 different text names: %s" % sorted(set(TEXTS_DE) ^ set(TEXTS_EN)))
    for name, en in TEXTS_EN.items():
        a, b = re.findall(r"%[ds]", en), re.findall(r"%[ds]", TEXTS_DE[name])
        check(a == b, "MOD-021 placeholders of %s: en %s, de %s" % (name, a, b))
        check(TEXTS_DE[name].strip() != "", "MOD-021 empty German text " + name)


@test
def hooks_run_the_game_functions_first():
    g = Game()
    g.run(r"""
    local component = {}
    PlayerInputComponent.registerGlobalPlayerActionEvents(component, "VEHICLE")
    eq(T.playerEvents, 1, "MOD-030 the game's registerGlobalPlayerActionEvents still runs")
    eq(T.playerEventsArgs[1], component, "MOD-030 with its component"); eq(T.playerEventsArgs[2], "VEHICLE", "MOD-030 and context")
    ok(T.events.PLAYER.MR_TOGGLE ~= nil, "MOD-030 WIN-010 MR_TOGGLE registered")
    eq(T.toggleBeforeGame, false, "MOD-030 after the game's function, not before")

    local mission = g_currentMission
    T.missionDraws = 0
    FSBaseMission.draw(mission)
    eq(T.missionDraws, 1, "MOD-031 the game's draw still runs"); eq(T.drawArg, mission, "MOD-031 with the mission")
    T_console("modRevealShow")
    T.texts = {}
    FSBaseMission.draw(mission)
    ok(T_has("MOD REVEAL"), "MOD-031 WIN-019 the window is drawn from the mission's draw")
    eq(T.textsAtGameDraw, 0, "MOD-031 after the game's draw: nothing of the window was drawn before it")
    """)


@test
def hooks_only_once_when_scripts_load_again():
    g = Game()
    g.run("first = {pic = PlayerInputComponent.registerGlobalPlayerActionEvents, draw = FSBaseMission.draw, display = ModRevealDisplay}")
    g.reload()
    g.run(r"""
    eq(PlayerInputComponent.registerGlobalPlayerActionEvents, first.pic, "MOD-032 registerGlobalPlayerActionEvents hooked once")
    eq(FSBaseMission.draw, first.draw, "MOD-032 FSBaseMission.draw hooked once")
    ok(ModRevealDisplay ~= first.display, "the scripts were loaded again")
    T.missionDraws = 0
    FSBaseMission.draw(g_currentMission)
    eq(T.missionDraws, 1, "MOD-032 the game's draw runs once per frame")
    T.events.PLAYER = {}
    PlayerInputComponent.registerGlobalPlayerActionEvents({}, nil)
    eq(T.events.PLAYER.MR_TOGGLE.target, ModRevealDisplay, "MOD-032 the hook registers the newest window")
    T_console("modRevealShow"); T.texts = {}
    FSBaseMission.draw(g_currentMission)
    ok(T_has("MOD REVEAL"), "MOD-032 the hook draws the newest window")
    """)


@test
def loads_without_the_hooked_game_parts():
    g = Game(setup='PlayerInputComponent = nil; FSBaseMission = {INGAME_NOTIFICATION_INFO = 3}')
    g.run(r"""
    eq(PlayerInputComponent, nil, "MOD-033 PlayerInputComponent left alone")
    eq(FSBaseMission.draw, nil, "MOD-033 FSBaseMission.draw left alone")
    ok(#ModReveal.mods == 0, "loaded")
    T_console("modRevealShow"); T.texts = {}
    T_listener():draw()
    ok(T_has("MOD REVEAL"), "MOD-033 WIN-019 without the mission hook the listener draws the window")
    """)
