"""Restore W-RC6 footman mass in the hash-pinned Spell Fixes v3 map.

The main checkout contains unrelated, newer/different editable work. Keep it
untouched: this feature owns a complete protected baseline and a two-file source
overlay. Build using the repository builder with an isolated ROOT.
"""
from pathlib import Path
import argparse
import collections
import ctypes as c
import difflib
import hashlib
import importlib.util
import json
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = ROOT / "build" / "799x-rc6-mass-v1"
TITLE = "799X RC6 Mass Restored v1"
NAME = TITLE + ".w3x"
MAPS = Path.home() / "Documents/Warcraft III/Maps"
PREDECESSOR = MAPS / "Tests/799X/Shared Balance/799X Spell Fixes v3.w3x"
DONOR = MAPS / "Reforged Footmen Frenzy/Reforged_Footmen_Frenzy_v7.9.9W-rc6.w3x"
BASE_SHA = "d44f0c87fb48928437cced785fe38aa3b75d5287bbf70d104e60e9c4b6483151"
DONOR_SHA = "830b60abd5c7cae999b5b562925d7a54c2b5ed96238277f7431eab9660bc409a"
BASELINE = HERE / "release" / PREDECESSOR.name
OUTPUT = STAGE / "build/799x" / NAME
sys.path.insert(0, str(ROOT / "tools"))
from map_archive import Archive
CFG = json.loads((ROOT / "tools.local.json").read_bytes())
RX = re.compile(r"(?ms)^function (\w+) takes\b.*?^[ \t]*endfunction")
TOKEN = re.compile(r'''"(?:\\.|[^"\\])*"|'[^']*'|//[^\n]*|\w+|[^\s]''')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def functions(j):
    found = list(RX.finditer(j))
    result = {m[1]: m[0] for m in found}
    assert len(result) == len(found) == len(re.findall(r"(?m)^function ", j))
    return result


def tokens(j):
    return [m[0] for m in TOKEN.finditer(j) if not m[0].startswith("//")]


def once(s, a, b):
    assert s.count(a) == 1, (a[:120], s.count(a))
    return s.replace(a, b)


def normalized(blob):
    return blob.decode("utf-8-sig").replace("\r\n", "\n")


def donor_reference():
    reference = HERE / "rc6-footman-reference.j"
    if reference.exists():
        blob = reference.read_bytes()
        expected = json.loads((HERE / "reference.json").read_bytes())
        assert sha(blob) == expected["reference_sha256"]
        return normalized(blob)
    assert sha(DONOR.read_bytes()) == DONOR_SHA
    with Archive(CFG["stormlib"], DONOR) as a:
        j = normalized(a.read("war3map.j"))
    ff = functions(j)
    roots = {
        "Trig_eight_Actions", "Trig_eight_Conditions",
        "Trig_MASS_timer_Actions", "Trig_MASS_PRE_START_BONUS_Actions",
        "InitTrig_MASS_PRE_START_BONUS", "Trig_Mass_START_Actions",
        "InitTrig_Mass_START", "Trig_Mass_END_Actions", "InitTrig_Mass_END",
        "Trig_eight_mass_bonus_Actions", "InitTrig_eight_mass_bonus",
        "Trig_eight_start_timer_Actions", "InitTrig_eight_start_timer",
        "Trig_set_spawn_variables_Actions",
    }
    pending = list(roots)
    # Include exact condition/enumeration helpers, not the rest of the game.
    while pending:
        n = pending.pop()
        for dep in re.findall(r"\b(Trig_\w+)\s*(?:\(|\))", ff[n]):
            if dep in ff and dep not in roots:
                roots.add(dep)
                pending.append(dep)
    blob = ("\n\n".join(ff[n] for n in sorted(roots)) + "\n").encode()
    reference.write_bytes(blob)
    (HERE / "reference.json").write_text(json.dumps({
        "donor_map": DONOR.name, "donor_sha256": DONOR_SHA,
        "reference_sha256": sha(blob), "functions": sorted(roots),
    }, indent=2), encoding="utf8")
    return normalized(blob)


def footman_branch(original):
    """Extract ONLY slot zero, without changing W's eligibility/stat logic."""
    front, rest = original.split("        set udg_X_base=31\n")
    front = once(front, "exitwhen udg_X_base > 13", "exitwhen udg_X_base > 0")
    tail_start = "        set udg_X_playernumber=udg_X_playernumber + 1\n"
    assert rest.count(tail_start) == 1
    result = front + tail_start + rest.split(tail_start)[1]
    assert "udg_X_base=31" not in result
    assert "exitwhen udg_X_base > 0" in result
    return result


def patch_script(prior, reference):
    old, w = functions(prior), functions(reference)
    donor = footman_branch(w["Trig_eight_Actions"])
    # Keep the existing current-map army counter correct. This is bookkeeping,
    # not a spawn limiter: W's CountLivingPlayerUnitsOfTypeId guard remains.
    tracked = once(
        donor,
        "                    set udg_spawned_unit[udg_X]=GetLastCreatedUnit()",
        "                    set udg_spawned_unit[udg_X]=GetLastCreatedUnit()\n"
        "                    call GroupAddUnit(AXArmy[udg_X_playernumber], udg_spawned_unit[udg_X])",
    )
    # Every helper used by this donor branch must already be identical to W.
    deps = set(re.findall(r"\b(Trig_eight_\w+)\(", donor)) - {"Trig_eight_Actions"}
    for dep in deps:
        assert tokens(old[dep]) == tokens(w[dep]), dep
    # Full bonus/start/end action and callback closures must remain W-identical.
    same = set()
    pending = [
        "Trig_MASS_timer_Actions", "Trig_MASS_PRE_START_BONUS_Actions",
        "InitTrig_MASS_PRE_START_BONUS", "Trig_Mass_START_Actions",
        "InitTrig_Mass_START", "Trig_Mass_END_Actions", "InitTrig_Mass_END",
        "Trig_eight_mass_bonus_Actions", "InitTrig_eight_mass_bonus",
    ]
    while pending:
        n = pending.pop()
        if n in same:
            continue
        assert tokens(old[n]) == tokens(w[n]), n
        same.add(n)
        pending.extend(dep for dep in re.findall(r"\b(Trig_\w+)\s*(?:\(|\))", w[n])
                       if dep in w and dep not in same)
    process = once(
        old["FFGS_ProcessIndex"],
        "    local integer pn= 1\n",
        "    local integer pn= 1\n"
        "    // W-RC6 footmen use the original base spawn, cap, stats and autosend.\n"
        "    // ExecuteFunc is needed because the preserved GUI action is below us.\n"
        "    if idx == 0 then\n"
        '        call ExecuteFunc("Trig_eight_Actions")\n'
        "        return\n"
        "    endif\n",
    )
    disabled = (
        "function F35_MassEnabled takes nothing returns boolean\n"
        "    // W-RC6 has visible, invulnerable footmen at the owning base before mass.\n"
        "    // Disable the newer hidden center-wall staging for this restoration.\n"
        "    return false\n"
        "endfunction"
    )
    changes = {
        "Trig_eight_Actions": tracked,
        "FFGS_ProcessIndex": process,
        "F35_MassEnabled": disabled,
    }
    result = prior
    for n, f in changes.items():
        result = once(result, old[n], f)
    new = functions(result)
    actual = {n for n in old.keys() | new.keys() if old.get(n) != new.get(n)}
    assert actual == set(changes), actual
    # All global initializers, structs and script outside functions are untouched.
    assert RX.sub("", result) == RX.sub("", prior)
    stripped = tracked.replace(
        "\n                    call GroupAddUnit(AXArmy[udg_X_playernumber], udg_spawned_unit[udg_X])", ""
    )
    assert tokens(stripped) == tokens(donor)
    assert tokens(new["F35_MassEnabled"]) == tokens(
        "function F35_MassEnabled takes nothing returns boolean\nreturn false\nendfunction"
    )
    return result, {
        "changed_functions": sorted(changes),
        "w_identical_helpers": sorted(deps),
        "w_identical_mass_functions": sorted(same),
        "footman_branch_matches_w_except_army_bookkeeping": True,
        "globals_and_unrelated_functions_unchanged": True,
    }


def protected_sources():
    folders = [ROOT / "projects" / family / "src" for family in ("799x", "solo", "ffa", "mini")]
    paths = [p for folder in folders for p in folder.rglob("*") if p.is_file()]
    paths += [ROOT / "projects" / f / "project.json" for f in ("799x", "solo", "ffa")]
    paths += [ROOT / "AGENTS.md", ROOT / "tools.local.json", ROOT / "Build-Map.ps1"]
    return {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in sorted(paths)}


def prepare():
    assert not OUTPUT.exists(), "Choose a new version rather than overwrite a build."
    if not BASELINE.exists():
        assert sha(PREDECESSOR.read_bytes()) == BASE_SHA
        main = MAPS / "799X" / PREDECESSOR.name
        assert sha(main.read_bytes()) == BASE_SHA
        BASELINE.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(PREDECESSOR, BASELINE)
    assert sha(BASELINE.read_bytes()) == BASE_SHA
    (STAGE / "tools").mkdir(parents=True, exist_ok=True)
    protected = protected_sources()
    (STAGE / "protected-workspace.json").write_text(json.dumps(protected, indent=2), encoding="utf8")
    reference = donor_reference()
    with Archive(CFG["stormlib"], BASELINE) as a:
        prior = normalized(a.read("war3map.j"))
        info = a.read("war3map.w3i")
    j, evidence = patch_script(prior, reference)
    info = info[:28] + TITLE.encode() + info[info.index(0, 28):]
    sources = HERE / "src"
    sources.mkdir(exist_ok=True)
    (sources / "war3map.j").write_bytes(j.encode())
    (sources / "war3map.w3i").write_bytes(info)
    (HERE / "project.json").write_text(json.dumps({
        "map_type": "799X", "release": BASELINE.name, "sha256": BASE_SHA,
        "source_payloads": 2, "source_overlay": True,
        "output": NAME, "donor_sha256": DONOR_SHA,
        "note": "Feature-owned installed-map baseline; main project/src intentionally not overwritten.",
    }, indent=2), encoding="utf8")
    stage_project = STAGE / "projects/799x"
    (stage_project / "release").mkdir(parents=True, exist_ok=True)
    shutil.copy2(BASELINE, stage_project / "release" / BASELINE.name)
    shutil.copytree(sources, stage_project / "src", dirs_exist_ok=True)
    shutil.copy2(HERE / "project.json", stage_project / "project.json")
    shutil.copy2(ROOT / "tools.local.json", STAGE / "tools.local.json")
    (STAGE / "restore.diff").write_text("".join(difflib.unified_diff(
        prior.splitlines(True), j.splitlines(True),
        fromfile=PREDECESSOR.name + "/war3map.j", tofile=NAME + "/war3map.j",
    )), encoding="utf8")
    (STAGE / "source-parity.json").write_text(json.dumps(evidence, indent=2), encoding="utf8")
    print(json.dumps(evidence, indent=2))


class FindData(c.Structure):
    _fields_ = [
        ("name", c.c_char * 260), ("plain", c.c_char_p),
        *[(n, c.c_uint32) for n in ("hash", "block", "size", "flags", "compressed", "low", "high", "locale")],
    ]


def enumerate_entries(a):
    lib = a.lib
    lib.SFileFindFirstFile.argtypes = [c.c_void_p, c.c_char_p, c.POINTER(FindData), c.c_char_p]
    lib.SFileFindFirstFile.restype = c.c_void_p
    lib.SFileFindNextFile.argtypes = [c.c_void_p, c.POINTER(FindData)]
    lib.SFileFindNextFile.restype = c.c_bool
    lib.SFileFindClose.argtypes = [c.c_void_p]
    d = FindData()
    h = lib.SFileFindFirstFile(a.handle, b"*", c.byref(d), None)
    assert h and h != c.c_void_p(-1).value
    result = []
    try:
        while True:
            result.append(d.name.decode("utf8"))
            if not lib.SFileFindNextFile(h, c.byref(d)):
                break
    finally:
        lib.SFileFindClose(h)
    assert len(result) == len(set(result))
    return result


def verify_map():
    assert sha(BASELINE.read_bytes()) == BASE_SHA
    with Archive(CFG["stormlib"], BASELINE) as a, Archive(CFG["stormlib"], OUTPUT) as b:
        before = normalized(a.read("war3map.j"))
        after = normalized(b.read("war3map.j"))
        expected, evidence = patch_script(before, donor_reference())
        assert after == expected
        assert b.read("war3map.j") == (HERE / "src/war3map.j").read_bytes()
        assert b.read("war3map.w3i") == (HERE / "src/war3map.w3i").read_bytes()
        # Resolve important filenames before enumeration. Unknown entries are
        # still compared by pseudo-name; edits append rather than compact.
        for name in ("war3map.j", "war3map.w3i", "(attributes)", "(listfile)", "(signature)"):
            for arc in (a, b):
                try:
                    arc.read(name)
                except KeyError:
                    pass
        all_before = enumerate_entries(a)
        changed = []
        untouched = 0
        for name in all_before:
            if name in ("(attributes)", "(listfile)", "(signature)"):
                continue
            x, y = a.read(name), b.read(name)
            if x != y:
                changed.append(name)
            else:
                untouched += 1
        assert sorted(changed) == ["war3map.j", "war3map.w3i"], changed
        assert len(enumerate_entries(b)) == len(all_before)
    protected = json.loads((STAGE / "protected-workspace.json").read_bytes())
    assert protected_sources() == protected, "Existing workspace source edits were modified."
    report = dict(evidence, output=NAME, sha256=sha(OUTPUT.read_bytes()),
                  predecessor_sha256=BASE_SHA, donor_sha256=DONOR_SHA,
                  all_predecessor_entries=len(all_before),
                  untouched_payloads=untouched, changed_payloads=changed,
                  full_archive_contents_preserved=True, original_workspace_untouched=True,
                  live_game_test=False, verified=True)
    (STAGE / "mass-verification.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report, indent=2))


def build():
    spec = importlib.util.spec_from_file_location("rc6_repository_builder", ROOT / "tools/build_map.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = STAGE
    module.build("799x", NAME)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("prepare", "build", "verify"))
    action = parser.parse_args().action
    {"prepare": prepare, "build": build, "verify": verify_map}[action]()
