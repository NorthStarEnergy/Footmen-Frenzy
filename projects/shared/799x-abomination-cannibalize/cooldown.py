"""Build the 120-second cooldown follow-up from the installed Cannibalize map."""

import json
import shutil
import struct
import sys

import build as prior
from map_archive import Archive

FEATURE = prior.HERE / "cooldown-v6"
STAGE = prior.ROOT / "build/799x-cannibalize-cooldown-v6"
TITLE = "799X RC6 Mass Cannibalize v6"
NAME = TITLE + ".w3x"
OUTPUT = STAGE / "build/799x" / NAME
EVIDENCE = FEATURE / "verification.json"
PREDECESSOR = "799X RC6 Mass Cannibalize v5.w3x"
PREDECESSOR_SHA = "a894a4d2833e9e668df7eab4f358d18ab41a53e25f6ec73564a9a926af579554"
BASE = FEATURE / "release" / PREDECESSOR
COOLDOWN = 120.0


def edit_cooldown(entry, blob):
    objects = prior.editor.Objects(blob, True)
    if entry == "war3map.w3a":
        mod = objects.find(prior.ABILITY, "acdn", 1)
        assert mod is not None and mod[1] in (1, 2)
        assert struct.unpack("<iif", mod[2]) == (1, 0, 0.0)
        original = mod[2]
        mod[2] = original[:8] + struct.pack("<f", COOLDOWN)
    else:
        mod = objects.find(prior.ABILITY, "aub1", 1)
        assert mod is not None and mod[1] == 3
        original = mod[2]
        assert original.endswith(b"up to 1,200 HP).\0")
        mod[2] = original[:-1] + f"|nCooldown: {COOLDOWN:g} seconds.\0".encode()
    changed = objects.encode()
    mod[2] = original
    assert objects.encode() == blob
    return changed


def build():
    assert not OUTPUT.exists()
    if not BASE.exists():
        installed = prior.ACTIVE / PREDECESSOR
        assert prior.sha(installed) == prior.sha(prior.MAPS / "799X" / PREDECESSOR) == PREDECESSOR_SHA
        BASE.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(installed, BASE)
    assert prior.sha(BASE) == PREDECESSOR_SHA
    with Archive(prior.CFG["stormlib"], BASE) as old:
        payloads = {n: edit_cooldown(n, old.read(n)) for n in ("war3map.w3a", "war3mapSkin.w3a")}
        info = old.read("war3map.w3i")
        payloads["war3map.w3i"] = info[:28] + TITLE.encode() + info[info.index(0, 28):]
        payloads["war3map.j"] = old.read("war3map.j")
    source = FEATURE / "src"
    source.mkdir(exist_ok=True)
    for name, blob in payloads.items():
        (source / name).write_bytes(blob)
    project = STAGE / "projects/799x"
    (project / "release").mkdir(parents=True, exist_ok=True)
    shutil.copy2(BASE, project / "release" / PREDECESSOR)
    shutil.copytree(source, project / "src", dirs_exist_ok=True)
    shutil.copy2(prior.ROOT / "tools.local.json", STAGE / "tools.local.json")
    meta = dict(map_type="799X", release=PREDECESSOR, sha256=PREDECESSOR_SHA, output=NAME, source_overlay=True)
    (FEATURE / "project.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
    shutil.copy2(FEATURE / "project.json", project / "project.json")
    prior.build_map.ROOT = STAGE
    prior.build_map.build("799x", NAME)
    verify()


def verify():
    payloads = {p.name: p.read_bytes() for p in (FEATURE / "src").iterdir() if p.is_file()}
    assert prior.sha(BASE) == PREDECESSOR_SHA
    with Archive(prior.CFG["stormlib"], BASE) as old, Archive(prior.CFG["stormlib"], OUTPUT) as new:
        for name, blob in payloads.items():
            assert new.read(name) == blob
        for name in ("war3map.w3a", "war3mapSkin.w3a"):
            assert edit_cooldown(name, old.read(name)) == payloads[name]
        abilities = prior.merged(new, "w3a")
        read = lambda field, rank=0, ptr=0: prior.cell(abilities, prior.ABILITY, field, rank, ptr)
        assert read("acdn", 1) == COOLDOWN
        assert read("Can1", 1, 1) == 48.0
        assert read("Can2", 1, 2) == 1200.0 and read("adur", 1) == 25.0
        assert (read("ahky"), read("abpx"), read("abpy")) == ("C", 2, 2)
        assert read("aub1", 1).endswith(f"Cooldown: {COOLDOWN:g} seconds.")
        internal = {"(attributes)", "(listfile)", "(signature)"}
        for name in set(payloads) | internal | {"war3map.wts"}:
            prior.optional(old, name)
            prior.optional(new, name)
        all_entries = prior.checks.enumerate_entries(old)
        assert set(map(str.casefold, all_entries)) == set(map(str.casefold, prior.checks.enumerate_entries(new)))
        changes = [n for n in all_entries if n not in internal and old.read(n) != new.read(n)]
        assert {n.casefold() for n in changes} == {n.casefold() for n in payloads if n != "war3map.j"}
    result = dict(map=NAME, sha256=prior.sha(OUTPUT), predecessor_sha256=PREDECESSOR_SHA,
                  ability=prior.ABILITY, cooldown_seconds=COOLDOWN, original_entries_checked=len(all_entries),
                  changed_payloads=changes, live_game_test=False)
    EVIDENCE.write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps(result, indent=2))


def verify_install():
    verified = json.loads(EVIDENCE.read_bytes())
    installed, preserved = [], []
    for directory in (prior.ACTIVE, prior.MAPS / "799X"):
        active = [p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in (".w3x", ".w3m")]
        assert len(active) == 1 and active[0].name == NAME and prior.sha(active[0]) == verified["sha256"]
        installed.append(str(active[0]))
    for directory in (prior.ACTIVE / "Test Archives", prior.MAPS / "Archive/799X"):
        previous = [p for p in directory.rglob(PREDECESSOR) if prior.sha(p) == PREDECESSOR_SHA]
        assert previous, directory
        preserved.append(str(previous[0]))
    delivery = dict(installed=installed, archived=preserved, sha256=verified["sha256"])
    (FEATURE / "delivery.json").write_text(json.dumps(delivery, indent=2), encoding="utf8")
    print(json.dumps(delivery, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--verify-install"]:
        verify_install()
    elif sys.argv[1:] == ["--verify"]:
        verify()
    else:
        assert not sys.argv[1:], "Use no arguments to build, --verify, or --verify-install."
        build()
