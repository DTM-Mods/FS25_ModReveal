"""A small stand-in for Farming Simulator 25, enough to run Mod Reveal's real scripts offline.

The two shipped scripts (in the modDesc.xml order) are loaded unchanged into Lua 5.1 (the lupa package) on top of
stubs for the engine globals they touch: the mod manager, the store, the mission, XML and text files, input
bindings, text and rectangle drawing. Every file the scripts read or write lives in memory (`Game.vfs`); nothing is
written to disk.

Tests register with `@test`, build a game with `Game(...)` and check in Lua with `eq(actual, expected, "ID what")` /
`ok(condition, "ID what")`, or in Python with `check(condition, "ID what")`. The check messages start with the IDs
of the requirements in docs/specs they check.
"""
import os
import re
import xml.etree.ElementTree as ET

try:
    import lupa.lua51 as lupa_lua  # lupa 2.x ships several Lua versions; the game runs 5.1
except ImportError:  # pragma: no cover - older lupa with one embedded Lua
    import lupa as lupa_lua

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD_DESC = ET.parse(os.path.join(PROJ, "modDesc.xml")).getroot()
SCRIPTS = [e.get("filename") for e in MOD_DESC.iter("sourceFile")]
TEXTS_EN = {e.get("name"): e.get("text") for e in ET.parse(os.path.join(PROJ, "translations/l10n_en.xml")).iter("text")}
TEXTS_DE = {e.get("name"): e.get("text") for e in ET.parse(os.path.join(PROJ, "translations/l10n_de.xml")).iter("text")}
PROFILE = "/profile/"
OUT = PROFILE + "modSettings/FS25_ModReveal/"
MODS = "/mods/"

# GIANTS Lua has `continue`, Lua 5.1 doesn't: the copy the tests load turns it into an empty `do end`, the way
# DTM-Mods/.github ci/fs25_mod.py does in its Lua check. The shipped files are never changed.
CONTINUE_RE = re.compile(r"(?<![\w.:'\"])continue(?![\w])")

TESTS = []


def test(fn):
    TESTS.append(fn)
    return fn


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def read_script(rel):
    src = open(os.path.join(PROJ, rel), "rb").read().decode("utf-8")
    return CONTINUE_RE.sub("do end", src)


# ---------------------------------------------------------------------------------------------------------------
# Engine stubs on the Lua side
# ---------------------------------------------------------------------------------------------------------------
ENGINE = r"""
T = {log = {}, texts = {}, rects = {}, listeners = {}, events = {}, context = "PLAYER", contexts = {}, cursor = false,
     visible = {}, priority = {}, consoleCmds = {}, notifications = {}, bold = false, align = 0, color = {1, 1, 1, 1},
     playerEvents = 0, missionDraws = 0, date = "2026-12-02 10:30", active = {}, all = nil}

-- the mod's log lines (and the console commands' output)
print = function(...)
    local parts = {}
    for i = 1, select("#", ...) do parts[i] = tostring((select(i, ...))) end
    table.insert(T.log, table.concat(parts, " "))
end
g_currentModName = "FS25_ModReveal"
g_currentModDirectory = "/mods/FS25_ModReveal/"
g_gameVersionDisplay = "1.5.0.1"
g_gameVersion = "1.5.0.1-raw"
g_time = 0
GS_PRIO_VERY_LOW = 5
Utils = {appendedFunction = function(old, new) return function(...) old(...); new(...) end end}
function addModEventListener(l) table.insert(T.listeners, l) end
function addConsoleCommand(name, description, func, target)
    T.consoleCmds[name] = {description = description, func = func, target = target}
end
function removeConsoleCommand(name) T.consoleCmds[name] = nil end
function getUserProfileAppPath() return "/profile/" end
function getDate(format)
    assert(format == "%Y-%m-%d %H:%M", "getDate format " .. tostring(format))
    return T.date
end
FileAccess = {WRITE = 2}

-- input
InputAction = {MR_TOGGLE = "MR_TOGGLE", MENU_BACK = "MENU_BACK", MENU_AXIS_UP_DOWN = "UD", MENU_AXIS_LEFT_RIGHT = "LR",
               MENU_PAGE_PREV = "PREV", MENU_PAGE_NEXT = "NEXT", MENU_EXTRA_1 = "EXTRA1", MENU_EXTRA_2 = "EXTRA2"}
Input = {MOD_LSHIFT = 1, MOD_RSHIFT = 2, MOD_LCTRL = 64, MOD_RCTRL = 128, MOD_LALT = 256, MOD_RALT = 512,
         KEY_i = 105, KEY_backspace = 8,
         MOUSE_BUTTON_LEFT = 1, MOUSE_BUTTON_RIGHT = 3, MOUSE_BUTTON_WHEEL_UP = 4, MOUSE_BUTTON_WHEEL_DOWN = 5}
function bitAND(a, b)
    local result, bit = 0, 1
    while a > 0 and b > 0 do
        if a % 2 == 1 and b % 2 == 1 then result = result + bit end
        a, b, bit = math.floor(a / 2), math.floor(b / 2), bit * 2
    end
    return result
end
PlayerInputComponent = {registerGlobalPlayerActionEvents = function(component, contextName)
    T.playerEvents = T.playerEvents + 1
    T.playerEventsArgs = {component, contextName}
    T.toggleBeforeGame = T.events.PLAYER ~= nil and T.events.PLAYER.MR_TOGGLE ~= nil   -- registered before the game's own?
end}
g_inputBinding = {
    setContext = function(self, name, createNew, deleteOld)
        table.insert(T.contexts, T.context)
        T.context = name
        if createNew then T.events[name] = {} end
    end,
    revertContext = function(self) T.context = table.remove(T.contexts) end,
    setShowMouseCursor = function(self, show) T.cursor = show end,
    registerActionEvent = function(self, action, target, callback, triggerUp, triggerDown, triggerAlways, startActive)
        T.events[T.context] = T.events[T.context] or {}
        T.events[T.context][action] = {target = target, callback = callback, triggerUp = triggerUp,
            triggerDown = triggerDown, triggerAlways = triggerAlways, startActive = startActive}
        if T.noEventId then return false, nil end
        return true, T.context .. ":" .. action
    end,
    setActionEventTextVisibility = function(self, id, visible) T.visible[id] = visible end,
    setActionEventTextPriority = function(self, id, priority) T.priority[id] = priority end
}
g_gui = {visible = false, currentGuiName = "ChatDialog", getIsGuiVisible = function(self) return self.visible end}

-- drawing
RenderText = {ALIGN_LEFT = 0, ALIGN_CENTER = 1, ALIGN_RIGHT = 2}
function drawFilledRect(x, y, w, h, r, g, b, a) table.insert(T.rects, {x = x, y = y, w = w, h = h, r = r, g = g, b = b, a = a}) end
function setTextBold(bold) T.bold = bold end
function setTextAlignment(align) T.align = align end
function setTextColor(r, g, b, a) T.color = {r, g, b, a} end
function renderText(x, y, size, text)
    assert(type(text) == "string", "renderText without a string")
    table.insert(T.texts, {x = x, y = y, size = size, text = text, bold = T.bold, align = T.align, color = T.color})
end
-- about 8 reference pixels per character at size 18
function getTextWidth(size, text) return size * #text * 0.25 end
function utf8Strlen(s) local _, n = string.gsub(s, "[^\128-\191]", ""); return n end
-- ASCII letters and Ä (string.lower depends on the C library's locale, the game's utf8ToLower doesn't)
function utf8ToLower(s)
    return (s:gsub("[A-Z]", function(c) return string.char(c:byte() + 32) end):gsub("\195\132", "\195\164"))
end
function unicodeToUtf8(u)
    if u < 128 then return string.char(u) end
    if u < 2048 then return string.char(192 + math.floor(u / 64), 128 + u % 64) end
    return string.char(224 + math.floor(u / 4096), 128 + math.floor(u / 64) % 64, 128 + u % 64)
end

-- texts
g_i18n = {getText = function(self, name, env)
    local value = T_TEXTS[name]
    if value == nil then error("missing text " .. tostring(name), 2) end
    return value
end}

-- the game
g_server = {}
FSBaseMission = {INGAME_NOTIFICATION_INFO = 3, draw = function(mission)
    T.missionDraws = T.missionDraws + 1; T.drawArg = mission; T.textsAtGameDraw = #T.texts
end}
function T_obj(env, farm)
    return {customEnvironment = env, getOwnerFarmId = function() return farm end}
end
g_currentMission = {
    missionInfo = {mapTitle = "Riverbend Springs", savegameIndex = 3, mapId = "MapUS"},
    missionDynamicInfo = {isMultiplayer = false},
    playerFarmId = 1,
    getFarmId = function(self) return self.playerFarmId end,
    addIngameNotification = function(self, kind, message) table.insert(T.notifications, {kind = kind, message = message}) end,
    hud = {visible = true, setIsVisible = function(self, v) self.visible = v end, getIsVisible = function(self) return self.visible end},
    vehicleSystem = {vehicles = {}},
    placeableSystem = {placeables = {}},
    handToolSystem = {handTools = {}}
}
g_storeManager = {items = {}, getItems = function(self) return self.items end}
g_modManager = {getActiveMods = function(self) return T.active end, getMods = function(self) return T.all end}

-- a mod item as the mod manager gives it; NONE removes a default field
NONE = {}
function T_mod(name, fields)
    local item = {modName = name, title = name, version = "1.0.0.0", author = "Someone", modDir = "/mods/" .. name .. "/"}
    for k, v in pairs(fields or {}) do if v == NONE then item[k] = nil else item[k] = v end end
    return item
end

-- test helpers ---------------------------------------------------------------------------------------------------
function eq(actual, expected, what)
    if actual ~= expected then
        error(string.format("%s: expected %s, got %s", what or "value", tostring(expected), tostring(actual)), 2)
    end
end
function ok(condition, what)
    if not condition then error(tostring(what or "condition failed"), 2) end
end
function T_listener() return T.listeners[#T.listeners] end
function T_console(name)
    local c = T.consoleCmds[name]
    if c == nil then error("no console command " .. name, 2) end
    return c.target[c.func](c.target)
end
function T_logHas(line)
    for _, l in ipairs(T.log) do if l == line then return true end end
    return false
end
function T_logCount(line)
    local n = 0
    for _, l in ipairs(T.log) do if l == line then n = n + 1 end end
    return n
end
function T_logStarting(prefix)
    for _, l in ipairs(T.log) do if l:sub(1, #prefix) == prefix then return l end end
    return nil
end
-- one frame of the game: time goes on, update, then the mission's draw (with the mod's hook) and the listener's draw
function T_frame(dt)
    dt = dt or 16
    g_time = g_time + dt
    T_listener():update(dt)
end
function T_draw()
    T.texts, T.rects = {}, {}
    FSBaseMission.draw(g_currentMission)
    T_listener():draw()
    return #T.texts
end
function T_find(text)
    for _, t in ipairs(T.texts) do if t.text == text then return t end end
    return nil
end
function T_has(text) return T_find(text) ~= nil end
function T_findAll(text)
    local found = {}
    for _, t in ipairs(T.texts) do if t.text == text then table.insert(found, t) end end
    return found
end
function T_starting(prefix)
    for _, t in ipairs(T.texts) do if t.text:sub(1, #prefix) == prefix then return t end end
    return nil
end
-- the red part of a color, rounded: 0.85 gold, 0.08 dark, 0.12 green, 0.96 cream, 0.5 sage (dim), 0.91 straw,
-- 0.93 orange (warn), 0.86 red (bad), 0.55 green (good), 0.18 selected row
function T_red(color) return math.floor((color.r or color[1]) * 100 + 0.5) / 100 end
-- the rectangle drawn behind a text that starts dx reference pixels into it (tags: 7, tabs: centered)
function T_rectAt(x, y)
    for i = #T.rects, 1, -1 do
        local r = T.rects[i]
        if x >= r.x - 1e-9 and x <= r.x + r.w + 1e-9 and y >= r.y - 1e-9 and y <= r.y + r.h + 1e-9 then return r end
    end
    return nil
end
function T_tagColor(text)
    local t = T_find(text)
    if t == nil then error("tag not drawn: " .. text, 2) end
    local r = T_rectAt(t.x + 1 / 1920, t.y)
    return T_red(r)
end
function T_press(action, value)
    local event = (T.events[T.context] or {})[action]
    if event == nil then error("action " .. tostring(action) .. " is not registered in context " .. tostring(T.context), 2) end
    event.callback(event.target, action, value or 1)
end
function T_click(text, button)
    local t = T_find(text)
    if t == nil then error("text not drawn: " .. text, 2) end
    local x = t.x
    if t.align == RenderText.ALIGN_RIGHT then x = x - 2 / 1920 elseif t.align == RenderText.ALIGN_LEFT then x = x + 2 / 1920 end
    T_listener():mouseEvent(x, t.y + 2 / 1080, true, false, button or Input.MOUSE_BUTTON_LEFT)
end
function T_key(unicode, sym, modifier, isDown)
    if isDown == nil then isDown = true end
    T_listener():keyEvent(unicode, sym, modifier or 0, isDown)
end
function T_type(text)
    for i = 1, #text do local b = text:byte(i); T_key(b, b, 0, true); T_key(b, b, 0, false) end
end
-- the titles of the rows drawn, in order (the row texts at the title column)
function T_rows()
    local rows = {}
    for _, t in ipairs(T.texts) do
        if math.abs(t.x - (165 + 60) / 1920) < 1e-9 and t.size == 18 / 1080 then table.insert(rows, t.text) end
    end
    return table.concat(rows, ",")
end
function T_selected() local list = ModRevealDisplay.getList(); return list[T_selIndex()] end
function T_selIndex()
    T_draw()
    for _, t in ipairs(T.texts) do
        if math.abs(t.x - (165 + 60) / 1920) < 1e-9 and t.size == 18 / 1080 and t.bold then
            for i, e in ipairs(ModRevealDisplay.getList()) do if e.title == t.text then return i end end
        end
    end
    return nil
end
"""


# ---------------------------------------------------------------------------------------------------------------
# One game with the mod loaded
# ---------------------------------------------------------------------------------------------------------------
class Game:
    """setup: Lua run after the engine stubs and before the scripts (mod items in T.active / T.all, stubs to change).
    files: path -> text put into the in-memory file system first (modDesc.xml of fake mods, zips, saved lists)."""

    def __init__(self, setup="", files=None, load_map=True):
        self.lua = lupa_lua.LuaRuntime(unpack_returned_tuples=True)
        self.vfs = dict(files or {})     # path -> text (or bytes for zips)
        self.writes = []                 # every path written, in order
        self.fail = set()                # paths that can't be created
        self.handles = {}
        self.next_handle = 100
        g = self.lua.globals()
        g.T_TEXTS = self.lua.table_from(TEXTS_EN)
        g.WRITES = lambda: len(self.writes)      # files written so far
        self._file_stubs(g)
        self.lua.execute(ENGINE)
        if setup:
            self.lua.execute(setup)
        self.load_scripts()
        if load_map:
            self.run('T_listener():loadMap("map.i3d")')

    def load_scripts(self):
        for rel in SCRIPTS:
            self.lua.execute("local src, name = ...; assert(loadstring(src, name))()", read_script(rel), "@" + rel)

    def reload(self, setup=""):
        """leave the map, change the setup, load the scripts again (as the game does) and load the map"""
        self.run("T_listener():deleteMap()")
        if setup:
            self.run(setup)
        self.load_scripts()
        self.run('T_listener():loadMap("map.i3d")')

    def run(self, code):
        self.lua.execute(code)

    def ev(self, expr):
        return self.lua.eval(expr)

    def text(self, name):
        return self.vfs.get(OUT + name)

    def lines(self, name):
        content = self.text(name)
        check(content is not None, "%s was not written" % name)
        return content.split("\r\n")

    # files: plain files through createFile / fileWrite / delete, XML through the XML functions ------------------
    def _file_stubs(self, g):
        def parts(key):
            path, _, attr = key.partition("#")
            out = []
            for p in path.split("."):
                m = re.match(r"(\w+)\((\d+)\)$", p)
                out.append((m.group(1), int(m.group(2))) if m else (p, 0))
            return out, attr or None

        def find(handle, key, create=False):
            path, attr = parts(key)
            node = self.handles[handle][1]
            if path[0][0] != node.tag:
                return None, attr
            for tag, index in path[1:]:
                children = [c for c in node if c.tag == tag]
                while create and len(children) <= index:
                    children.append(ET.SubElement(node, tag))
                if index >= len(children):
                    return None, attr
                node = children[index]
            return node, attr

        def new_handle(entry):
            self.next_handle += 1
            self.handles[self.next_handle] = entry
            return self.next_handle

        def load(name, path):
            content = self.vfs.get(path)
            if content is None:
                return 0
            try:
                root = ET.fromstring(content)
            except ET.ParseError:
                return 0
            return new_handle(["xml", root, path])

        def create_xml(name, path, root):
            if path in self.fail:
                return 0
            return new_handle(["xml", ET.Element(root), path])

        def save_xml(handle):
            kind, root, path = self.handles[handle]
            self.vfs[path] = ET.tostring(root, encoding="unicode")
            self.writes.append(path)

        def get_string(handle, key):
            node, attr = find(handle, key)
            if node is None:
                return None
            if attr:
                return node.get(attr)
            return (node.text or "").strip() or None

        def has(handle, key):
            node, attr = find(handle, key)
            return node is not None and (attr is None or node.get(attr) is not None)

        def set_string(handle, key, value):
            assert isinstance(value, str), "setXMLString %s with %r" % (key, value)
            node, attr = find(handle, key, create=True)
            node.set(attr, value)

        def set_bool(handle, key, value):
            assert isinstance(value, bool), "setXMLBool %s with %r" % (key, value)
            node, attr = find(handle, key, create=True)
            node.set(attr, "true" if value else "false")

        def get_int(handle, key):
            v = get_string(handle, key)
            return None if v is None else int(v)

        def get_bool(handle, key):
            v = get_string(handle, key)
            return None if v is None else v.lower() == "true"

        def create_file(path, mode):
            assert mode == 2, "createFile mode %r" % (mode,)
            if path in self.fail:
                return 0
            return new_handle(["file", [], path])

        def file_write(handle, content):
            assert isinstance(content, str), "fileWrite with %r" % (content,)
            self.handles[handle][1].append(content)

        def delete(handle):
            entry = self.handles.pop(handle)
            if entry[0] == "file":
                self.vfs[entry[2]] = "".join(entry[1])
                self.writes.append(entry[2])

        def file_exists(path):
            return path in self.vfs

        def create_folder(path):
            self.vfs.setdefault(path, "<folder>")

        g.loadXMLFile, g.createXMLFile, g.saveXMLFile = load, create_xml, save_xml
        g.getXMLString, g.getXMLInt, g.getXMLBool, g.hasXMLProperty = get_string, get_int, get_bool, has
        g.setXMLString, g.setXMLBool = set_string, set_bool
        g.createFile, g.fileWrite, g.delete = create_file, file_write, delete
        g.fileExists, g.createFolder = file_exists, create_folder


def moddesc(version=None, author=None, desc_version=None, multiplayer=None, scripts=0, specs=0, store=0, is_map=False,
            deps=()):
    """the text of a fake mod's modDesc.xml"""
    out = ['<modDesc descVersion="%s">' % desc_version if desc_version is not None else "<modDesc>"]
    if author is not None:
        out.append("<author>%s</author>" % author)
    if version is not None:
        out.append("<version>%s</version>" % version)
    if multiplayer is not None:
        out.append('<multiplayer supported="%s"/>' % ("true" if multiplayer else "false"))
    if scripts:
        out.append("<extraSourceFiles>%s</extraSourceFiles>" % "".join('<sourceFile filename="s%d.lua"/>' % i for i in range(scripts)))
    if specs:
        out.append("<specializations>%s</specializations>" % "".join('<specialization name="s%d"/>' % i for i in range(specs)))
    if store:
        out.append("<storeItems>%s</storeItems>" % "".join('<storeItem xmlFilename="i%d.xml"/>' % i for i in range(store)))
    if is_map:
        out.append('<maps><map id="m"/></maps>')
    if deps:
        out.append("<dependencies>%s</dependencies>" % "".join("<dependency>%s</dependency>" % d for d in deps))
    out.append("</modDesc>")
    return "".join(out)


def mod_files(name, zipped=True, **desc):
    """modDesc.xml (and the zip next to it) of a fake mod in /mods/"""
    files = {MODS + name + "/modDesc.xml": moddesc(**desc)}
    if zipped:
        files[MODS + name + ".zip"] = "<zip>"
    return files
