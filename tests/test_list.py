"""Collecting the mod list (docs/specs/list.md)."""
from harness import MODS, Game, check, mod_files, test

# a lookup by mod name, for the Lua side
BY_NAME = r"""
function M(name)
    for _, list in ipairs({ModReveal.mods, ModReveal.dlcs, ModReveal.unused or {}}) do
        for _, e in ipairs(list) do if e.modName == name then return e end end
    end
    error("no entry " .. name, 2)
end
function NAMES(list) local out = {}; for _, e in ipairs(list) do table.insert(out, e.modName) end; return table.concat(out, ",") end
"""


@test
def no_mod_manager_no_lists():
    for setup in ("g_modManager = nil", "g_modManager = {}",
                  "g_modManager = {getActiveMods = function() return 5 end, getMods = function() return 5 end}"):
        g = Game(setup=setup)
        g.run(r"""
        eq(#ModReveal.mods, 0, "LIST-010 no mods"); eq(#ModReveal.dlcs, 0, "LIST-010 no DLC")
        eq(ModReveal.unused, nil, "LIST-050 not used unknown")
        """)
    g = Game(setup='T.active = {T_mod("FS25_A")}', files=mod_files("FS25_A"))
    g.run(BY_NAME + 'eq(NAMES(ModReveal.mods), "FS25_A", "LIST-010 the active mods")')
    g.reload('T.active = {T_mod("FS25_B"), T_mod("FS25_C")}')
    g.run(BY_NAME + 'eq(NAMES(ModReveal.mods), "FS25_B,FS25_C", "LIST-010 read again on every load")')


@test
def dlc_by_flag_or_name():
    g = Game(setup=r"""T.active = {T_mod("pdlc_one", {title = "One DLC"}), T_mod("FS25_Flagged", {isDLC = true}),
        T_mod("FS25_Mod"), T_mod("FS25_pdlc_not")}""")
    g.run(BY_NAME + r"""
    eq(NAMES(ModReveal.dlcs), "FS25_Flagged,pdlc_one", "LIST-011 DLC by isDLC or the pdlc_ prefix")
    eq(NAMES(ModReveal.mods), "FS25_Mod,FS25_pdlc_not", "LIST-011 everything else is a mod")
    ok(M("pdlc_one").isDLC and not M("FS25_Mod").isDLC, "LIST-011 isDLC")
    """)


@test
def item_fields_cleaned():
    g = Game(setup=r"""T.active = {
        T_mod("FS25_A", {title = "  My \n  Mod\t", version = "", author = "  Ann  B "}),
        {title = "Nameless"},
        T_mod("FS25_C", {title = NONE, version = " 2.0 ", author = NONE}),
        T_mod("FS25_D", {title = "   "})}""")
    g.run(BY_NAME + r"""
    local a = M("FS25_A")
    eq(a.title, "My Mod", "LIST-012 whitespace collapsed and trimmed"); eq(a.author, "Ann B", "LIST-012 author cleaned")
    eq(a.version, nil, "LIST-012 an empty version is none")
    eq(M("?").title, "Nameless", "LIST-012 a mod without a name is named ?")
    eq(M("FS25_C").title, "FS25_C", "LIST-012 no title: the mod name"); eq(M("FS25_C").version, "2.0", "LIST-012 version trimmed")
    eq(M("FS25_C").author, nil, "LIST-012 no author")
    eq(M("FS25_D").title, "FS25_D", "LIST-012 a blank title counts as none")
    """)


@test
def item_optional_fields():
    files = {**mod_files("FS25_S", multiplayer=True, scripts=3), **mod_files("FS25_Z", multiplayer=True)}
    g = Game(setup=r"""T.active = {
        T_mod("FS25_H", {fileHash = "abc123", isMultiplayerSupported = false, isDirectory = true,
                         description = "<b>Hello</b>  big\n<i>world</i>", hasScripts = true}),
        T_mod("FS25_E", {fileHash = "", isMultiplayerSupported = "yes", isDirectory = "no", description = 5, modDir = NONE}),
        T_mod("FS25_N", {fileHash = 12345}),
        T_mod("FS25_S", {hasScripts = true}),
        T_mod("FS25_Z", {isMultiplayerSupported = false, hasScripts = true})}""", files=files)
    g.run(BY_NAME + r"""
    local h, e = M("FS25_H"), M("FS25_E")
    eq(h.hash, "abc123", "LIST-013 file hash"); eq(e.hash, nil, "LIST-013 an empty hash is none")
    eq(M("FS25_N").hash, nil, "LIST-013 a hash that isn't text is none")
    eq(h.isMultiplayer, false, "LIST-013 isMultiplayerSupported false"); eq(e.isMultiplayer, nil, "LIST-013 only true or false count")
    eq(h.isFolder, true, "LIST-013 isDirectory true"); eq(e.isFolder, nil, "LIST-013 isDirectory not a boolean")
    eq(h.description, "Hello big world", "LIST-013 tags removed, whitespace collapsed"); eq(e.description, nil, "LIST-013 no text")
    eq(h.numScripts, 1, "LIST-013 hasScripts counts as one script")
    eq(M("FS25_S").numScripts, 3, "LIST-021 the source files of modDesc.xml")
    eq(M("FS25_Z").numScripts, 1, "LIST-021 at least 1 when the item has scripts")
    eq(M("FS25_Z").isMultiplayer, false, "LIST-021 the item's multiplayer flag wins over modDesc.xml")
    """)


@test
def load_order_remembered():
    g = Game(setup='T.active = {T_mod("FS25_C"), T_mod("pdlc_x"), T_mod("FS25_A"), T_mod("FS25_B")}')
    g.run(BY_NAME + r"""
    eq(M("FS25_C").loadIndex, 1, "LIST-014 place 1"); eq(M("FS25_A").loadIndex, 3, "LIST-014 place 3 (DLC count)")
    eq(M("FS25_B").loadIndex, 4, "LIST-014 place 4")
    """)


@test
def moddesc_path():
    files = {"/elsewhere/ModDesc.XML": '<modDesc descVersion="77"/>',
             MODS + "FS25_Dir/modDesc.xml": '<modDesc descVersion="88"/>',
             MODS + "FS25_Bad/modDesc.xml": "<modDesc",
             MODS + "FS25_Zip/modDesc.xml": '<modDesc descVersion="99"/>'}
    g = Game(setup=r"""T.active = {
        T_mod("FS25_File", {modFile = "/elsewhere/ModDesc.XML", modDir = "/mods/FS25_Dir/"}),
        T_mod("FS25_Dir"),
        T_mod("FS25_Zip", {modFile = "/mods/FS25_Zip.zip"}),
        T_mod("FS25_NoDir", {modDir = NONE}),
        T_mod("FS25_Missing"),
        T_mod("FS25_Bad"),
        T_mod("pdlc_dlc", {modDir = "/mods/FS25_Dir/"})}""", files=files)
    g.run(BY_NAME + r"""
    eq(M("FS25_File").descVersion, 77, "LIST-020 the item's modFile when it ends in modDesc.xml, case ignored")
    eq(M("FS25_Dir").descVersion, 88, "LIST-020 else modDesc.xml in modDir")
    eq(M("FS25_Zip").descVersion, 99, "LIST-020 a modFile that isn't a modDesc.xml is not used")
    eq(M("FS25_NoDir").descVersion, nil, "LIST-020 without a path nothing is read")
    eq(M("FS25_Missing").descVersion, nil, "LIST-020 a missing file"); eq(M("FS25_Bad").descVersion, nil, "LIST-020 a file that can't be loaded")
    eq(M("FS25_Missing").isMultiplayer, nil, "LIST-020 nothing read: multiplayer unknown")
    eq(M("pdlc_dlc").descVersion, 88, "LIST-020 DLC read their modDesc.xml too")
    """)


@test
def moddesc_values():
    files = {**mod_files("FS25_Full", version="3.1", author="Desc Author", desc_version=116, multiplayer=True, scripts=2,
                         specs=3, store=4, is_map=True),
             **mod_files("FS25_NoMP", multiplayer=False),
             **mod_files("FS25_Plain"),
             **mod_files("FS25_Own", version="9.9", author="Other")}
    g = Game(setup=r"""T.active = {T_mod("FS25_Full", {version = NONE, author = NONE}), T_mod("FS25_NoMP"),
        T_mod("FS25_Plain"), T_mod("FS25_Own", {version = "1.0", author = "Item Author"})}""", files=files)
    g.run(BY_NAME + r"""
    local f = M("FS25_Full")
    eq(f.descVersion, 116, "LIST-021 descVersion"); eq(f.isMultiplayer, true, "LIST-021 multiplayer supported")
    eq(f.numScripts, 2, "LIST-021 source files"); eq(f.numSpecializations, 3, "LIST-021 specializations")
    eq(f.numStoreItems, 4, "LIST-021 store items"); eq(f.isMap, true, "LIST-021 a map")
    eq(f.version, "3.1", "LIST-021 version from modDesc.xml"); eq(f.author, "Desc Author", "LIST-021 author from modDesc.xml")
    eq(M("FS25_NoMP").isMultiplayer, false, "LIST-021 supported false")
    local p = M("FS25_Plain")
    eq(p.isMultiplayer, false, "LIST-021 no multiplayer element: not for multiplayer")
    eq(p.isMap, false, "LIST-021 not a map"); eq(p.numScripts + p.numSpecializations + p.numStoreItems, 0, "LIST-021 nothing to count")
    eq(M("FS25_Own").version, "1.0", "LIST-021 the item's version wins"); eq(M("FS25_Own").author, "Item Author", "LIST-021 the item's author wins")
    """)


@test
def dependencies_in_order_at_most_100():
    deps = ["FS25_One", "", "FS25_Two"] + ["FS25_D%d" % i for i in range(150)]
    g = Game(setup='T.active = {T_mod("FS25_Deps")}', files=mod_files("FS25_Deps", deps=deps))
    g.run(BY_NAME + r"""
    local d = M("FS25_Deps").dependencies
    eq(d[1], "FS25_One", "LIST-022 first"); eq(d[2], "FS25_Two", "LIST-022 empty skipped, order kept")
    eq(#d, 99, "LIST-022 at most 100 read (one of them empty)"); eq(d[99], "FS25_D96", "LIST-022 the 100th")
    """)


@test
def counts_stop_at_10000():
    g = Game(setup=r"""T.active = {T_mod("FS25_Big")}
        local has = hasXMLProperty
        hasXMLProperty = function(xml, key)
            if key:find("^modDesc%.storeItems%.storeItem") then return true end
            return has(xml, key)
        end""", files=mod_files("FS25_Big"))
    g.run(BY_NAME + 'eq(M("FS25_Big").numStoreItems, 10000, "LIST-023 counts stop at 10000")')


@test
def zip_or_folder():
    files = {**mod_files("FS25_Zip"), **mod_files("FS25_Folder", zipped=False), **mod_files("FS25_Slashes"),
             **mod_files("FS25_Said", zipped=False)}
    g = Game(setup=r"""T.active = {T_mod("FS25_Zip"), T_mod("FS25_Folder"), T_mod("FS25_NoDir", {modDir = NONE}),
        T_mod("FS25_Slash", {modDir = "/"}), T_mod("FS25_Slashes", {modDir = "/mods/FS25_Slashes//"}),
        T_mod("FS25_Said", {isDirectory = false}), T_mod("pdlc_x", {modDir = "/mods/nothing/"})}""", files=files)
    g.run(BY_NAME + r"""
    eq(M("FS25_Zip").isFolder, false, "LIST-030 a zip"); eq(M("FS25_Folder").isFolder, true, "LIST-030 no zip: a folder")
    eq(M("FS25_NoDir").isFolder, nil, "LIST-030 no modDir: unknown"); eq(M("FS25_Slash").isFolder, nil, "LIST-030 modDir / : unknown")
    eq(M("FS25_Slashes").isFolder, false, "LIST-030 trailing slashes removed")
    eq(M("FS25_Said").isFolder, false, "LIST-030 the item's isDirectory wins")
    eq(M("pdlc_x").isFolder, nil, "LIST-030 DLC are not checked")
    eq(M("FS25_Zip").fileName, "FS25_Zip.zip", "LIST-032 zip file name")
    eq(M("FS25_Folder").fileName, "FS25_Folder/", "LIST-032 folder file name")
    eq(M("FS25_NoDir").fileName, "FS25_NoDir.zip", "LIST-032 unknown: .zip")
    eq(M("pdlc_x").fileName, "pdlc_x", "LIST-032 DLC file name")
    eq(ModReveal.summary.folders, 1, "LIST-070 folders")
    """)
    # no zip found for any mod: the check is taken as broken
    g = Game(setup='T.active = {T_mod("FS25_A"), T_mod("FS25_B")}',
             files={**mod_files("FS25_A", zipped=False), **mod_files("FS25_B", zipped=False)})
    g.run(BY_NAME + r"""
    eq(M("FS25_A").isFolder, nil, "LIST-031 no zip anywhere: unknown"); eq(M("FS25_B").isFolder, nil, "LIST-031 unknown")
    eq(M("FS25_A").fileName, "FS25_A.zip", "LIST-031 LIST-032 no FOLDER file name"); eq(ModReveal.summary.folders, 0, "LIST-031 no folders")
    """)


@test
def duplicates_by_title():
    g = Game(setup=r"""T.active = {T_mod("FS25_A1", {title = "Same Mod"}), T_mod("FS25_A2", {title = "same mod"}),
        T_mod("FS25_B", {title = "Other"}), T_mod("pdlc_s", {title = "Same Mod"}), T_mod("pdlc_t", {title = "Same Mod"}),
        T_mod("FS25_U1", {title = "\195\132pfel"}), T_mod("FS25_U2", {title = "\195\164pfel"})}""")
    g.run(BY_NAME + r"""
    ok(M("FS25_A1").isDuplicate and M("FS25_A2").isDuplicate, "LIST-040 same title, case ignored")
    ok(not M("FS25_B").isDuplicate, "LIST-040 a single title")
    ok(not M("pdlc_s").isDuplicate and not M("pdlc_t").isDuplicate, "LIST-040 DLC never")
    ok(M("FS25_U1").isDuplicate and M("FS25_U2").isDuplicate, "LIST-040 LIST-060 case ignored with the game's utf8ToLower")
    eq(ModReveal.summary.duplicates, 4, "LIST-070 duplicates")
    """)


@test
def not_used_mods():
    files = mod_files("FS25_U", desc_version=116)
    common = r"""local active = {T_mod("FS25_A"), T_mod("pdlc_d")}
    T.active = active
    local unused = {T_mod("FS25_U", {title = "Zed", isDirectory = true}), T_mod("pdlc_u", {title = "A DLC"}),
                    T_mod("FS25_V", {title = "Vee"}), 5, {title = "no name"}}
    INSTALLED = {active[1], active[2], unused[1], unused[2], unused[3], unused[4], unused[5]}
    """
    g = Game(setup=common + "T.all = INSTALLED", files=files)
    g.run(BY_NAME + r"""
    eq(NAMES(ModReveal.unused), "pdlc_u,FS25_V,FS25_U", "LIST-051 LIST-060 not used: not active, tables with a name, by title")
    local u = M("FS25_U")
    eq(u.isActive, false, "LIST-051 not active"); eq(u.descVersion, nil, "LIST-051 modDesc.xml not read")
    eq(u.fileName, "FS25_U/", "LIST-051 LIST-032 folder file name from the item"); eq(M("pdlc_u").fileName, "pdlc_u", "LIST-051 DLC file name")
    eq(M("FS25_V").fileName, "FS25_V.zip", "LIST-051 zip file name"); eq(M("FS25_A").isActive, true, "active")
    eq(ModReveal.summary.unused, 3, "LIST-070 not used count")
    """)
    # getMods empty: the mods field; neither: unknown
    g = Game(setup=common + "T.all = {}; g_modManager.mods = INSTALLED", files=files)
    g.run(BY_NAME + 'eq(NAMES(ModReveal.unused), "pdlc_u,FS25_V,FS25_U", "LIST-050 g_modManager.mods when getMods is empty")')
    g = Game(setup=common + "g_modManager.getMods = nil; g_modManager.mods = INSTALLED", files=files)
    g.run(BY_NAME + 'eq(NAMES(ModReveal.unused), "pdlc_u,FS25_V,FS25_U", "LIST-050 g_modManager.mods without getMods")')
    g = Game(setup=common + "T.all = {}; g_modManager.mods = {}", files=files)
    g.run(BY_NAME + r"""eq(ModReveal.unused, nil, "LIST-050 no installed list: unknown")
        eq(ModReveal.summary.unused, nil, "LIST-070 not used unknown")""")
    g = Game(setup=common + "T.all = {active[1], active[2]}", files=files)
    g.run(BY_NAME + 'eq(#ModReveal.unused, 0, "LIST-050 a known list with nothing unused")')


@test
def lists_sorted_by_title_then_name():
    setup = r"""T.active = {T_mod("FS25_Z", {title = "alpha"}), T_mod("FS25_C", {title = "beta"}), T_mod("FS25_B", {title = "Alpha"}),
        T_mod("FS25_Y", {title = "\195\132rger"}), T_mod("FS25_X", {title = "\195\164rger"}),
        T_mod("pdlc_b", {title = "B"}), T_mod("pdlc_a", {title = "a"})}
        T.all = {T_mod("FS25_UB", {title = "b"}), T_mod("FS25_UA", {title = "A"})}"""
    g = Game(setup=setup)
    g.run(BY_NAME + r"""
    eq(NAMES(ModReveal.mods), "FS25_B,FS25_Z,FS25_C,FS25_X,FS25_Y", "LIST-060 by title, case ignored (also with utf8ToLower), then mod name")
    eq(NAMES(ModReveal.dlcs), "pdlc_a,pdlc_b", "LIST-060 DLC sorted"); eq(NAMES(ModReveal.unused), "FS25_UA,FS25_UB", "LIST-060 not used sorted")
    """)
    g = Game(setup="utf8ToLower = nil\n" + setup)
    g.run(BY_NAME + 'eq(NAMES(ModReveal.dlcs), "pdlc_a,pdlc_b", "LIST-060 case ignored without utf8ToLower")')


@test
def summary_counts():
    files = {**mod_files("FS25_Map", multiplayer=True, is_map=True, store=3),
             **mod_files("FS25_Script", multiplayer=True, scripts=2),
             **mod_files("FS25_NoMP", multiplayer=False, store=4),
             **mod_files("FS25_Folder", multiplayer=True, zipped=False),
             **mod_files("pdlc_big", multiplayer=False, is_map=True, scripts=1, store=50)}
    g = Game(setup=r"""T.active = {T_mod("FS25_Map"), T_mod("FS25_Script"), T_mod("FS25_NoMP"), T_mod("FS25_Folder"),
        T_mod("FS25_Unknown", {modDir = NONE}), T_mod("pdlc_big")}
        g_storeManager.items = {{customEnvironment = "FS25_NoMP", name = "Thing"}}""", files=files)
    g.run(r"""
    local s = ModReveal.summary
    eq(s.mods, 5, "LIST-070 mods"); eq(s.dlcs, 1, "LIST-070 DLC")
    eq(s.maps, 1, "LIST-070 maps (not DLC)"); eq(s.scripts, 1, "LIST-070 script mods (not DLC)")
    eq(s.notMultiplayer, 1, "LIST-070 not for multiplayer: false only, not unknown, not DLC")
    eq(s.folders, 1, "LIST-070 folders"); eq(s.duplicates, 0, "LIST-070 duplicates")
    eq(s.storeItems, 7, "LIST-070 store items of modDesc.xml added up (not DLC)")
    eq(s.unused, nil, "LIST-070 not used unknown"); eq(s.idle, 0, "LIST-070 nothing counted yet")
    ModReveal.computeUsage()
    eq(ModReveal.summary.idle, 1, "LIST-070 USE-014 mods with nothing in game")
    """)


@test
def not_used_zip_or_folder():
    files = {**mod_files("FS25_A"), **mod_files("FS25_Zipped"), **mod_files("FS25_Unzipped", zipped=False)}
    setup = r"""T.active = {T_mod("FS25_A")}
    T.all = {T.active[1], T_mod("FS25_Zipped"), T_mod("FS25_Unzipped"), T_mod("FS25_Said", {isDirectory = false}),
             T_mod("pdlc_u"), T_mod("FS25_NoDir", {modDir = NONE})}"""
    g = Game(setup=setup, files=files)
    g.run(BY_NAME + r"""
    eq(M("FS25_Unzipped").isFolder, true, "LIST-051 LIST-030 a not used mod without a zip is a folder")
    eq(M("FS25_Unzipped").fileName, "FS25_Unzipped/", "LIST-051 LIST-032 an unzipped not used mod shows as <name>/")
    eq(M("FS25_Zipped").isFolder, false, "LIST-051 a not used zip"); eq(M("FS25_Zipped").fileName, "FS25_Zipped.zip", "LIST-051 zip file name")
    eq(M("FS25_Said").isFolder, false, "LIST-051 the item's isDirectory wins")
    eq(M("pdlc_u").isFolder, nil, "LIST-051 a DLC isn't checked"); eq(M("pdlc_u").fileName, "pdlc_u", "LIST-051 DLC file name")
    eq(M("FS25_NoDir").isFolder, nil, "LIST-051 LIST-030 no modDir: unknown")
    eq(ModReveal.summary.folders, 0, "LIST-070 folders count the active mods only")
    """)
    # the check found no active mod's zip: not trusted for the not used mods either
    g = Game(setup=setup, files={**mod_files("FS25_A", zipped=False), **mod_files("FS25_Zipped"), **mod_files("FS25_Unzipped", zipped=False)})
    g.run(BY_NAME + r"""
    eq(M("FS25_Unzipped").isFolder, nil, "LIST-051 LIST-031 no active zip found: unknown")
    eq(M("FS25_Unzipped").fileName, "FS25_Unzipped.zip", "LIST-051 LIST-031 LIST-032 unknown: .zip")
    """)
