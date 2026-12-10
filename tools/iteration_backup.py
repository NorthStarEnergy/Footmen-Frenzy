"""Checkpoint the active Footmen sources and deliver queued snapshots."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from zipfile import ZipFile, ZIP_DEFLATED
import msvcrt

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "build" / "iteration-backups"
TRANSFER = Path(r"\\RYAN\Users\Ryan1\Transfer") / "Footmen Frenzy"
BRANCH = "codex/footmen-iterations"
URL = "https://github.com/NorthStarEnergy/Footmen-Frenzy.git"
FAMILIES = ("799x", "solo", "ffa")
LOG = ROOT / "CHANGELOG.md"
TOP = (".gitattributes", ".gitignore", "AGENTS.md", "README.md", "Build-Map.ps1",
       "tools.local.example.json", "tools/build_map.py", "tools/map_archive.py",
       "tools/Install-Wc3Map.ps1", "tools/iteration_backup.py", "HANDOFF.md")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def snapshot(args):
    now = datetime.now(timezone.utc)
    key = now.strftime("%Y%m%dT%H%M%S%fZ")
    title = "Source checkpoint"
    detail = "Current workspace sources for 799X, Solo Foots, and FFA Foots."
    if args.project:
        output = ROOT / "build" / args.project / args.name
        report = json.loads(output.with_suffix(".verification.json").read_text())
        if not report["verified"] or report["project"] != args.project or digest(output) != report["sha256"]:
            raise ValueError("Verification record does not match the delivered map")
        title = f"{args.project} — {args.name}"
        detail = f"Installed and verified. Map SHA256 `{report['sha256']}`. {report['checked_payloads']} payloads checked."
    note = " ".join((args.note or "").split())
    log = LOG.read_text(encoding="utf-8") if LOG.exists() else "# Footmen iteration changelog\n"
    log += f"\n## {now.isoformat(timespec='seconds')} · {title}\n\n{note or detail}\n"
    if note:
        log += f"\n{detail}\n"
    files = [ROOT / p for p in TOP]
    for folder in ["shared", "projects/shared", *(f"projects/{p}" for p in FAMILIES)]:
        for p in (ROOT / folder).rglob("*"):
            if p.is_file() and not any(x.startswith(".") or x == "__pycache__" for x in p.relative_to(ROOT).parts) and p.suffix != ".pyc":
                files.append(p)
    pending = QUEUE / (key + ".pending")
    with ZipFile(pending, "w", ZIP_DEFLATED, compresslevel=1) as archive:
        for p in files:
            archive.write(p, p.relative_to(ROOT))
        archive.writestr("CHANGELOG.md", log)
    pending.replace(QUEUE / (key + ".zip"))
    write_log(LOG, log.encode("utf-8"))


def write_log(path, data):
    tmp = path.with_suffix(".md.pending")
    tmp.write_bytes(data)
    tmp.replace(path)


def to_ryan(path):
    TRANSFER.mkdir(exist_ok=True)
    dest = TRANSFER / path.name
    expected = digest(path)
    if not dest.exists():
        tmp = dest.with_suffix(".zip.pending")
        shutil.copyfile(path, tmp)
        if digest(tmp) != expected:
            raise IOError("Network copy checksum mismatch")
        tmp.rename(dest)
    elif digest(dest) != expected:
        raise IOError(f"Conflicting archive: {dest}")
    with ZipFile(path) as z:
        write_log(TRANSFER / "CHANGELOG.md", z.read("CHANGELOG.md"))


def to_github(path):
    # A disposable worktree and index keep the user's branch and staging area intact.
    ref = "refs/heads/" + BRANCH
    def git(*args, env=None):
        return subprocess.check_output(["git", *args], cwd=ROOT, env=env, encoding="utf-8").strip()
    remote = git("ls-remote", URL, ref)
    parent = remote.split()[0] if remote else None
    if parent:
        git("fetch", "--no-tags", URL, ref)
        if git("log", "-1", "--format=%s", parent) == "Footmen checkpoint " + path.stem:
            return
    with tempfile.TemporaryDirectory(dir=QUEUE) as tmp:
        tree = Path(tmp) / "tree"
        with ZipFile(path) as archive:
            archive.extractall(tree)
        if parent:
            previous = git("show", parent + ":CHANGELOG.md")
            if not (tree / "CHANGELOG.md").read_text(encoding="utf-8").startswith(previous + "\n"):
                raise ValueError("GitHub changelog diverged. Local checkpoint preserved.")
        env = dict(os.environ, GIT_DIR=git("rev-parse", "--absolute-git-dir"),
                   GIT_WORK_TREE=str(tree), GIT_INDEX_FILE=str(Path(tmp) / "index"))
        git("-C", str(tree), "add", "-A", "--", ".", env=env)
        obj = git("write-tree", env=env)
        commit = git("commit-tree", obj, *(["-p", parent] if parent else []),
                     "-m", "Footmen checkpoint " + path.stem)
        git("lfs", "push", URL, commit)
        git("push", URL, commit + ":" + ref)
        if git("ls-remote", URL, ref).split()[0] != commit:
            raise IOError("Could not verify GitHub checkpoint")


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--initial", action="store_true")
    mode.add_argument("--retry", action="store_true")
    mode.add_argument("--project", choices=FAMILIES)
    parser.add_argument("--name")
    parser.add_argument("--note")
    args = parser.parse_args()
    QUEUE.mkdir(parents=True, exist_ok=True)
    with (QUEUE / "backup.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        if not args.retry:
            snapshot(args)
        failures = []
        pending = sorted(QUEUE.glob("*.zip"))
        for target, publish in [("ryan", to_ryan), ("github", to_github)]:
            for path in pending:
                marker = path.with_suffix("." + target)
                if marker.exists():
                    continue
                try:
                    publish(path)
                    marker.touch()
                except Exception as exc:
                    failures.append(f"{target}: {exc}")
                    break
        for path in pending:
            markers = [path.with_suffix("." + t) for t in ("ryan", "github")]
            if all(m.exists() for m in markers):
                path.unlink()
                for marker in markers:
                    marker.unlink()
        if failures:
            raise SystemExit("\n".join(failures))


if __name__ == "__main__":
    main()
