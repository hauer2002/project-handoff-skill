"""Replay the fictional preflight cases without modifying them."""
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE / "examples"
AS_OF = "2026-12-28T07:00:20Z"

def run(program, args, expected):
    p = subprocess.run(
        [sys.executable, "-B", str(HERE / program), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8",
        env=dict(os.environ, PYTHONIOENCODING="utf-8"),
    )
    if p.returncode != expected:
        raise RuntimeError(p.stderr or p.stdout)
    return json.loads(p.stdout)

def main():
    cases = [
        ("manifest", "tasks-active", "verified", "active"),
        ("missing", "tasks-complete-scope", "not_found_here", "no_active_observed"),
        ("wrong-version", "tasks-complete-scope", "digest_mismatch", "no_active_observed"),
        ("manifest", "tasks-complete-scope", "verified", "no_active_observed"),
        ("manifest", None, "verified", "unknown"),
    ]
    for manifest, tasks, f, t in cases:
        args = [EXAMPLES / (manifest + ".json"), "--fixture-as-of", AS_OF]
        if tasks:
            args += ["--tasks", EXAMPLES / (tasks + ".json")]
        out = run("preflight.py", args, int((f, t) != ("verified", "no_active_observed")))
        if (out["file"]["status"], out["tasks"]["status"], out["launched_task"]) != (f, t, False):
            raise RuntimeError(out)
        print(f"{manifest} / {tasks}: {f}, {t}")
    scope = run("codex_snapshot.py", [EXAMPLES / "codex-binding.json", EXAMPLES / "codex-completed-capture.json"], 0)
    if scope["scope_complete"] or scope["tasks"][0]["status"] != "completed":
        raise RuntimeError(scope)
    print("one completed Codex thread: full scope still unconfirmed")

if __name__ == "__main__":
    main()
