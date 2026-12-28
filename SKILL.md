---
name: project-handoff
description: Create or use an actionable handoff for unfinished work across chats, agents, or computers. Use when asked to consolidate decisions, switch threads or devices, or resume from a handoff index. Not for generic summaries, automatic dispatch, or scheduling.
---

# Project Handoff

Make one next action possible without making the recipient reread the conversation. A handoff is not permission to execute work, publish, send messages, modify settings, or overwrite a source.

## Choose the mode

- **Prepare a handoff:** Update the project's existing index if available. Create one only if needed. Keep long drafts and raw logs separate.
- **Resume work:** Read the index, then check live files and task state before acting under the current request. Permission to discuss content does not authorize editing the formal deliverable.
- **Report status:** Verify the smallest set of relevant facts. Do not start new work just to answer a status question.

## Reconcile before writing

1. Name the source of truth. Distinguish approved input, working draft, proof, release, archive, and extracted files. An explicit user choice beats modification time. Include the location and whether the intended recipient can access it. Never imply a local path is shared, or a file was opened if it was not.
2. Apply the latest relevant user decisions. Separate decisions from assistant suggestions, superseded instructions, and open questions. Preserve the reason for a decision only if it affects how to continue.
3. Describe what was actually verified. Separate **verified**, **user-confirmed**, **proposed**, and **unverified**. A draft in chat is not a saved file; an accepted request is not a completed result. A proof verifies only its scope. If part of the history is unavailable, state what you relied on.
4. Give one executable next step. Include the input, expected output, destination, success check, and what must not change. Ask only for decisions or access that cannot be resolved independently. Before starting, check whether equivalent work has already begun.
5. Read back the handoff. Verify references and preserve unrelated content. Keep this index current rather than creating stale copies.

## Optional preflight before resuming

When work depends on an approved input or may overlap another run, verify with the access already available. Opening the exact input establishes readability; without a trusted fingerprint, report its version as unverified. Report no active work observed only for a fresh query that fully covers the same work key. If the scope is incomplete, keep it unconfirmed, do not start duplicate work, and continue only with separately authorized, non-overlapping work.

If the full repository is available, use the [read-only preflight and schema](references/preflight.md). A standalone copy of this skill can use the same checks manually. Preflight is not authorization to act.

## Minimal handoff

- **Source of truth** — exact file or link, version, location, and access status.
- **Decisions and constraints** — what applies now and what must not change.
- **Status** — what exists, how it was checked, and what is still unverified.
- **Next action and acceptance** — output, destination, and how to verify it.
- **Open decisions** — only questions that genuinely block or change the work.
