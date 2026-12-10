"""Update the normal Solo and FFA tech timers on verified Shared Balance maps."""

import importlib.util
import json
from pathlib import Path
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = ROOT / "build/solo-ffa-tech-timing"
spec = importlib.util.spec_from_file_location(
    "map_support", HERE.parent / "799x-abomination-cannibalize/build.py"
)
support = importlib.util.module_from_spec(spec)
spec.loader.exec_module(support)
from map_archive import Archive


PROJECTS = {
    "solo": {
        "family": "Solo Foots",
        "baseline": "Solo Foots Shared Balance v5.w3x",
        "sha256": "ceb5983538688ed20ca623bf826a618ca212666a9106f8615fbd323930b0c739",
        "title": "Solo Foots Shared Balance v6",
        "timers": [(90, 110), (220, 240)],
    },
    "ffa": {
        "family": "FFA Foots",
        "baseline": "FFA Foots Shared Balance v4.w3x",
        "sha256": "657febc5aa6eb4ebb7fdbb30c0f87d4d804f8bf73d2a125f7aed4e65e5aa72a3",
        "title": "FFA Foots Shared Balance v5",
        "timers": [(60, 110), (100, 140)],
    },
}
START_TIMERS = re.compile(rb"(?ms)^function Trig_start_timers_Actions takes\b.*?^endfunction")
DLL = support.CFG["stormlib"]
MAPS = support.MAPS


def test_folder(key):
    """Return the active test track used for this family."""
    folder = MAPS / "Tests" / PROJECTS[key]["family"]
    return folder / "Shared Balance" if key == "solo" else folder


def update_timers(script, timers):
    """Replace only the two startup timer literals, preserving all other bytes."""
    match, = START_TIMERS.finditer(script)
    block = match[0]
    for tier, (old, new) in enumerate(timers, 1):
        call = f"call StartTimerBJ(udg_timer_tech_delay_t{tier}, false, "
        before = f"{call}{old:.2f})".encode("ascii")
        after = f"{call}{new:.2f})".encode("ascii")
        assert block.count(before) == 1, before
        block = block.replace(before, after)
    return script[:match.start()] + block + script[match.end():]


def verify_archive(before, after, payloads):
    """Account for every predecessor entry, including unnamed MPQ entries."""
    bookkeeping = {"(attributes)", "(listfile)", "(signature)"}
    for name in set(payloads) | bookkeeping | {r"Splats\LightningData.slk"}:
        support.optional(before, name)
        support.optional(after, name)
    entries = support.checks.enumerate_entries(before)
    assert {n.casefold() for n in support.checks.enumerate_entries(after)} == {
        n.casefold() for n in entries
    }
    changed = {n.casefold() for n in entries if n not in bookkeeping and before.read(n) != after.read(n)}
    assert changed == set(payloads), changed
    assert all(after.read(name) == expected for name, expected in payloads.items())
    return len(entries)


def build(key):
    """Compile and pack one family, then read back the entire map."""
    config = PROJECTS[key]
    feature = HERE / "maps" / key
    name = config["title"] + ".w3x"
    baseline = feature / "release" / config["baseline"]
    if not baseline.exists():
        test = test_folder(key) / baseline.name
        main = MAPS / config["family"] / baseline.name
        assert support.sha(test) == support.sha(main) == config["sha256"]
        baseline.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(test, baseline)
    assert support.sha(baseline) == config["sha256"]
    stage = STAGE / "projects" / key
    output = STAGE / "build" / key / name
    with Archive(DLL, baseline) as before:
        info = before.read("war3map.w3i")
        payloads = {
            "war3map.j": update_timers(before.read("war3map.j"), config["timers"]),
            "war3map.w3i": info[:28] + config["title"].encode("ascii") + info[info.index(0, 28):],
        }
        meta = dict(map_type=config["family"], release=baseline.name, sha256=config["sha256"],
                    output=name, source_overlay=True)
        for project in (feature, stage):
            src = project / "src"
            src.mkdir(parents=True, exist_ok=True)
            for entry, data in payloads.items():
                (src / entry).write_bytes(data)
            (project / "project.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
        (stage / "release").mkdir(exist_ok=True)
        shutil.copy2(baseline, stage / "release" / baseline.name)
        shutil.copy2(ROOT / "tools.local.json", STAGE / "tools.local.json")
        if not output.exists():
            support.build_map.ROOT = STAGE
            support.build_map.build(key, name)
        with Archive(DLL, output) as after:
            checked = verify_archive(before, after, payloads)
    result = dict(output=name, sha256=support.sha(output), predecessor_sha256=config["sha256"],
                  tech_unlock_seconds=[new for _, new in config["timers"]],
                  changed_entries=list(payloads), archive_entries_checked=checked, live_game_test=False)
    (feature / "verification.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps(result, indent=2))


def verify_install():
    """Check both active copies and both archived predecessors."""
    delivery = {}
    for key, config in PROJECTS.items():
        report = json.loads((HERE / "maps" / key / "verification.json").read_bytes())
        tests = test_folder(key)
        main = MAPS / config["family"]
        installed = []
        for folder in (tests, main):
            active, = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in (".w3x", ".w3m")]
            assert active.name == report["output"] and support.sha(active) == report["sha256"]
            installed.append(str(active))
        archived = []
        for folder in (tests / "Test Archives", MAPS / "Archive" / config["family"]):
            predecessor = next(p for p in folder.rglob(config["baseline"])
                               if support.sha(p) == config["sha256"])
            archived.append(str(predecessor))
        delivery[key] = dict(installed=installed, archived=archived, sha256=report["sha256"])
    (HERE / "delivery.json").write_text(json.dumps(delivery, indent=2), encoding="utf8")
    print(json.dumps(delivery, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--verify-install"]:
        verify_install()
    else:
        assert not sys.argv[1:], "Use no arguments to build both maps."
        for key in PROJECTS:
            build(key)
