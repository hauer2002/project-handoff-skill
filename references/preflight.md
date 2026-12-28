# Read-only handoff preflight

Requires Python 3.9+ with no third-party packages. Run `python scripts/preflight/demo.py` at the repository root. To run the tests directly, enter `scripts/preflight/` and run `python test_preflight.py`.

The manifest supplies a stable `work_key`, the exact `approved_file.path`, and optionally `approved_file.sha256` from a trusted approval record. Relative paths are interpreted relative to the manifest. The tool reads one regular file on the current computer. It does not retrieve cloud URLs or substitute another file. Readability alone does not confirm the approved version, and failure to read here says nothing about a file on a different machine.

Capture task evidence from an authorized task system: `work_key`, timezone-aware ISO `observed_at`, `source`, `scope_complete`, and `tasks`. Each task has an `id`, matching `work_key`, and `status`. Only set `scope_complete: true` when the authoritative query covers all relevant tasks, including pagination. A fresh active or waiting task blocks duplicated work even in partial evidence. Missing, stale, partial, or unknown evidence never clears the scope.

For Codex, read an explicitly bound thread through an authorized client or connector. Save the actual observation time and returned status as `{"observed_at": "...", "response": {"threadId": "...", "latestTurn": {"id": "...", "status": "..."}}}`. Store the trusted binding `{"work_key": "...", "thread_id": "..."}` separately. Run `python codex_snapshot.py binding.json capture.json` in the script folder and save its stdout to a new evidence file if needed. The adapter neither queries Codex by itself nor claims complete scope from one thread.

Then run `python preflight.py manifest.json --tasks evidence.json`. Use the clock override only for fictional replays. The result applies only at the observed time and scope; it is not an execution authorization, a concurrency lock, or a guarantee that the same work will not start later.
