"""Read one designated file and interpret scoped task evidence. Never starts work."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import sys

ACTIVE = {"queued", "pending", "inprogress", "running", "waitingforapproval",
          "waitingforinput", "waitingforuser", "in_progress", "waiting_for_approval",
          "waiting_for_input", "waiting_for_user"}
TERMINAL = {"completed", "failed", "cancelled", "canceled", "interrupted"}

def result(status, reason, **data):
    return dict(status=status, reason=reason, **data)

def stamp(raw):
    if not isinstance(raw, str) or "T" not in raw:
        raise ValueError("timestamp must use ISO 8601 with timezone")
    t = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("timestamp must contain timezone")
    return t

def read_json(path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)

def open_approved(spec, base):
    if not isinstance(spec, dict) or not isinstance(spec.get("path"), str) or not spec["path"].strip():
        return result("unknown", "no_approved_path")
    declared = spec.get("sha256")
    if declared is not None and (not isinstance(declared, str) or not re.fullmatch(r"[a-fA-F0-9]{64}", declared)):
        return result("unknown", "invalid_expected_sha256")
    win = PureWindowsPath(spec["path"])
    if win.drive and (os.name != "nt" or not win.is_absolute()):
        return result("unknown", "approved_path_requires_its_own_windows_environment", path=spec["path"])
    p = Path(spec["path"])
    p = p if p.is_absolute() else base / p
    fd = None
    try:
        # Inspect lstat first, then check the actually opened object again.
        before = p.lstat()
        if stat.S_ISLNK(before.st_mode):
            return result("unknown", "approved_path_is_symlink", path=spec["path"])
        if not stat.S_ISREG(before.st_mode):
            return result("not_regular", "approved_path_not_regular_file", path=spec["path"])
        flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
        fd = os.open(p, flags)
        opened = os.fstat(fd)
        if not stat.S_ISREG(opened.st_mode):
            return result("not_regular", "opened_object_not_regular_file", path=spec["path"])
        h = hashlib.sha256()
        with os.fdopen(fd, "rb") as f:
            fd = None
            for block in iter(lambda: f.read(1024 * 1024), b""):
                h.update(block)
            after = os.fstat(f.fileno())
        current = p.lstat()
        def identity(x):
            return (x.st_dev, x.st_ino, x.st_mode, x.st_size, x.st_mtime_ns, x.st_ctime_ns)
        if not identity(before) == identity(opened) == identity(after) == identity(current):
            return result("unknown", "path_or_content_changed_during_read", path=spec["path"])
    except (FileNotFoundError, NotADirectoryError):
        return result("not_found_here", "approved_path_missing_on_this_machine", path=spec["path"])
    except (OSError, ValueError):
        return result("unreadable", "read_failed_on_this_machine", path=spec["path"])
    finally:
        if fd is not None:
            os.close(fd)
    data = dict(path=spec["path"], observed_sha256=h.hexdigest(), bytes_read=after.st_size)
    if declared is None:
        return result("readable_version_unverified", "no_approved_fingerprint", **data)
    if h.hexdigest() != declared.lower():
        return result("digest_mismatch", "approved_fingerprint_does_not_match", **data)
    return result("verified", "opened_exact_path_and_verified_fingerprint", **data)

def check_tasks(work_key, evidence, now, max_age):
    if not isinstance(evidence, dict) or not evidence:
        return result("unknown", "no_task_evidence")
    if evidence.get("work_key") != work_key:
        return result("unknown", "wrong_work_scope")
    rows = evidence.get("tasks")
    source = evidence.get("source")
    if not isinstance(rows, list) or not isinstance(source, str) or not source.strip():
        return result("unknown", "malformed_task_evidence")
    try:
        age = (now - stamp(evidence.get("observed_at"))).total_seconds()
    except (TypeError, ValueError):
        return result("unknown", "bad_observation_timestamp")
    if age < 0:
        return result("unknown", "observation_in_future")
    ids, active = set(), set()
    malformed = False
    for row in rows:
        if not isinstance(row, dict):
            malformed = True
            continue
        k, ident, state = row.get("work_key"), row.get("id"), row.get("status")
        if k != work_key or not isinstance(ident, str) or not ident.strip() or not isinstance(state, str):
            malformed = True
            continue
        state = state.strip().lower()
        if ident in ids or state not in ACTIVE | TERMINAL:
            malformed = True
        ids.add(ident)
        if state in ACTIVE:
            active.add(ident)
    if age > max_age:
        return result("unknown", "observation_stale", last_seen_active_ids=sorted(active))
    if active:
        return result("active", "matching_work_is_active_or_waiting", active_ids=sorted(active))
    if malformed:
        return result("unknown", "unknown_status_or_inconsistent_task_list")
    if evidence.get("scope_complete") is not True:
        return result("unknown", "scope_not_fully_observed", observed_task_count=len(ids))
    return result("no_active_observed", "fresh_complete_scoped_snapshot", observed_task_count=len(ids))

def check(manifest, base, evidence, now, max_age):
    k = manifest.get("work_key") if isinstance(manifest, dict) else None
    if not isinstance(k, str) or not k.strip() or k != k.strip():
        return dict(file=result("unknown","invalid_manifest"), tasks=result("unknown","invalid_work_key"), ready_for_review=False)
    f = open_approved(manifest.get("approved_file"), base)
    t = check_tasks(k, evidence, now, max_age)
    return dict(work_key=k, file=f, tasks=t,
        ready_for_review=(f["status"] == "verified" and t["status"] == "no_active_observed"))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    p.add_argument("--tasks", type=Path)
    p.add_argument("--max-age-seconds", type=int, default=120)
    p.add_argument("--fixture-as-of", help="for reproducible synthetic demo; never treat as a live check")
    a = p.parse_args()
    if a.max_age_seconds < 1:
        p.error("--max-age-seconds must be positive")
    try:
        now = stamp(a.fixture_as_of) if a.fixture_as_of else datetime.now(timezone.utc)
        cfg = read_json(a.manifest)
    except (OSError, ValueError) as e:
        print(json.dumps({"error":"invalid_manifest_or_demo_clock","detail":type(e).__name__}))
        return 2
    task_error = False
    try:
        ev = read_json(a.tasks) if a.tasks else None
    except (OSError, ValueError):
        ev, task_error = None, True
    out = check(cfg, a.manifest.parent, ev, now, a.max_age_seconds)
    if task_error:
        out["tasks"] = result("unknown", "task_evidence_unreadable_or_invalid_json")
    out.update(mode="fixture" if a.fixture_as_of else "live_file_and_supplied_task_snapshot",
               checked_at=now.isoformat(), launched_task=False)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if out["ready_for_review"] else 1

if __name__ == "__main__":
    sys.exit(main())
