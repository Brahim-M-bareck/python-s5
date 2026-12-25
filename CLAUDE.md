@AGENTS.md

# Claude-specific notes

- Before editing, read the task file in `docs/phases/phase-N/TASK-ID.md` and verify the target path is in its **Allowed files** list.
- Never install packages, add CDN scripts, or modify shared config/lockfiles: those are owned exclusively by `P0-08` (and production deployment by `P4-05`).
- Never resolve a `PENDING` definition in `docs/DECISIONS_APPROVED.md` §3 on your own; refuse to implement `BLOCKED` tasks even if asked informally.
- Do not modify `AXIOME-docs/` or `docs/DECISIONS_APPROVED.md` unless your task explicitly lists them.
- Prefer running the exact test commands listed in the task's **Acceptance criteria / tests** section and report failures rather than weakening assertions.
