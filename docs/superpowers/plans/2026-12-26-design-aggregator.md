# Design Aggregator v1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let a user compare twelve working designs, refine a choice and build a consistent product from the approved result.

**Architecture:** Codex coordinates independent workers through an explicitly invoked skill. A local Python process manages private round files and serves the browser gallery. The coordinator handles feedback and approval in chat and transfers only approved decisions to the product.

**Tech Stack:** Codex skills and subagents, Python 3.11+ standard library, HTML, CSS, JavaScript and browser-based acceptance checks.

**Spec:** [Approved v1 design](../specs/2026-12-26-design-aggregator-design.md)

## Global Constraints

- Only explicit invocation launches exploration. Keep previews outside the product repository.
- Four skills, three previews each, same model, settings, prompt and inputs. Only skill and destination vary.
- No token budget, elapsed-time cutoff, automatic restart on silence or browser component picker.
- Keep personal data local. A team receives only approved product decisions and safe references.
- Use the existing product stack for implementation. Run checks on Windows first.

## Review Focus

1. A late writer after retry or approval cannot replace the chosen preview (task 4).
2. A gallery refresh during a comparison restores pins and a new arrival preserves live state (tasks 1–2).
3. A one-time round interrupted by a crash leaves no reusable preferences (task 6).
4. An earlier favorite with a reused slot ID resolves to its original preview (task 5).
5. A local style override leaves another page using the same component intact (task 7).

---

## File map and test conventions

Package the skill under `design-aggregator/`. Use `SKILL.md` for coordinator decisions, `references/worker.md` for the common task, `scripts/gallery.py` for private storage and serving, `scripts/web/` for comparison, and `scripts/preferences.py` for personal history. Keep tests and pilot instructions in `tests/` at repository root. Product files mentioned in task 7 belong to the user's target project.

Run commands from the repository root. Use Python unittest with temporary directories and a real loopback server. For browser tests use the local browser and record observed results in the test checklist during execution. Each task's commit covers only its listed files.

### Task 1 · Prove incremental publishing

**Create** `design-aggregator/scripts/gallery.py`, `design-aggregator/scripts/web/index.html`, `tests/test_gallery.py`.

**Interface:** `create_round(root: Path) -> Path`, `publish(round_dir: Path, slot: str, attempt: int) -> bool`, `serve(round_dir: Path) -> None`. CLI commands `python design-aggregator/scripts/gallery.py start` and `python design-aggregator/scripts/gallery.py publish ROUND A1 1`. Start prints the private round path and opens a loopback URL on an available port.

- [ ] Write `test_partial_round` to assert twelve initially pending slots, no exposure of incomplete files, then A1 and C1 ready while ten remain pending. In `test_private_paths` reject parent paths, linked files outside the round, brief files and missing assets.
- [ ] Run `python -m unittest discover -s tests -p test_gallery.py` and confirm the missing gallery implementation fails.
- [ ] Implement the server and minimal grid. Use per-attempt folders with index.html, thumb.png and local assets. Publish by atomically replacing a slot record after validation. Serve a read-only manifest and allowlisted assets only. Bind to 127.0.0.1, isolate preview scripts in sandboxed frames and block external requests. Poll every 2,000 ms without caching stale state.
- [ ] Repeat the test command and expect green. Start the gallery and publish two interactive fixtures from independent processes. Verify the second appears without refreshing while the first remains usable. Resolve browser or parallel file access issues before proceeding.
- [ ] Commit as `Serve a private gallery with incremental preview publication`.

### Task 2 · Compare working screens

**Modify** task 1's HTML. **Create** `design-aggregator/scripts/web/gallery.js`, `design-aggregator/scripts/web/gallery.css`, `tests/gallery.md`.

**Interface:** Each manifest entry carries round, slot, attempt, skill, challenge, status, thumbnail URL, preview URL and optional reason. Frames exchange normalized scroll positions and replay requests through source-checked messages. Use one round-specific browser storage key for pins.

- [ ] Write a browser scenario that pins A1 and C1, changes billing to yearly, publishes B1, refreshes and copies the shortlist. Expect the toggle to survive B1's arrival and pins to survive refresh.
- [ ] Run the scenario against task 1 and confirm comparison controls are missing.
- [ ] Add the fixed 3×4 grid, progress count, current-page reference, full-size view, linked scrolling, motion replay, two or three pinned views, mobile switching and a copy button with selectable text fallback. Render only changed slots. Keep keyboard controls and visible focus. Load live frames on demand.
- [ ] Repeat at 1440 and 390 CSS pixels. Verify clipboard text contains round-qualified IDs, linked scroll handles unequal page heights and a new slot preserves focus and scroll.
- [ ] Commit as `Compare pinned designs without interrupting live previews`.

### Task 3 · Run the same brief through four skills

**Create** `design-aggregator/SKILL.md`, `design-aggregator/references/worker.md`, `tests/pilot.md`. **Modify** `design-aggregator/scripts/gallery.py` and `tests/test_gallery.py`.

**Interface:** `prepare_brief(round_dir: Path, brief: dict) -> Path` writes a private shared brief. Worker inputs are the same instructions and snapshot plus the assigned skill and output directory. Map A–D to frontend-design, ui-ux-pro-max, design-taste-frontend and impeccable respectively.

- [ ] Add `test_shared_brief` asserting identical shared content for all workers and separate write destinations. Add a pilot brief for a pricing screen with a monthly/yearly switch and fixed plan data.
- [ ] Run the gallery tests and confirm the missing brief function fails.
- [ ] Implement explicit invocation, discovery of installed versions, snapshotting and worker launch. Give all workers matching settings and isolated contexts. Start four concurrently, queue excess work if needed and report capacity. Record the common prompt privately. Include the three challenges, scope boundary, sample data, simulated actions, responsive checks, replay and scroll support, thumbnail generation and individual publication in the worker instructions.
- [ ] Rerun the tests and pilot. Expect twelve labeled slots, working prices at both widths and matching shared inputs. Record observed overlap and any capacity limits. Verify a normal page request launches no gallery.
- [ ] Commit as `Coordinate four design skills from a shared brief`.

### Task 4 · Recover missing work and check variety

**Modify** `design-aggregator/SKILL.md`, `design-aggregator/scripts/gallery.py`, `design-aggregator/scripts/web/gallery.js`, `tests/test_gallery.py`, `tests/pilot.md`.

**Interface:** `retry(round_dir: Path, slot: str, reason: str) -> int` returns a new attempt number. `freeze(round_dir: Path) -> None` closes publication. Use one coordinator to serialize retry, freeze and publication decisions via the running server's private local control channel. Keep control credentials outside the served tree.

- [ ] Add `test_stale_publish` asserting attempt 1 fails after retry, attempt 2 succeeds and all writes fail after freeze. Add `test_failed_replacement` preserving the original. Script checks for a missing skill, quiet worker and similar layouts.
- [ ] Run the gallery tests and confirm missing retry support fails.
- [ ] Implement attempt ownership, queued and failed states, one automatic repair per broken preview and one targeted duplicate replacement per skill in the first round. Compare focal point, content arrangement and task path visually. Preserve cross-skill similarities with labels. Check agent status and files on silence. Offer wait, manual retry or build when uncertain. Explain missing skills and offer partial generation. Freeze and stop remaining workers on selection or cancellation.
- [ ] Repeat tests and pilot scenarios. Expect no silent restart, no overwritten winner and continued access to completed previews.
- [ ] Commit as `Recover failed previews and preserve independent comparisons`.

### Task 5 · Refine and combine through chat

**Modify** `design-aggregator/SKILL.md`, `design-aggregator/scripts/gallery.py`, `design-aggregator/scripts/web/gallery.js`, `tests/test_gallery.py`, `tests/pilot.md`.

**Interface:** `next_round(favorites: list[str]) -> list[tuple[str, str | None]]` returns (skill letter, source ID) assignments. Keep an exploration index keyed by round-qualified IDs such as R1-C2. Give a combined preview its own ID.

- [ ] Add `test_shortlist` for zero favorites yielding A–D, one C2 yielding three C assignments and C2 plus A1 yielding C and A. Add `test_earlier_id` resolving R1-C2 after R2-C2 exists.
- [ ] Run the gallery tests and confirm missing routing fails.
- [ ] Implement routing and retention of previous rounds. Accept typed references and screenshots, ask about ambiguous sources only, and use the chosen base for unspecified details. Show one responsive combined result for approval. Treat pins as comparison only. Stop generation on an explicit build choice.
- [ ] Rerun the tests and try “C2 with A1 navigation and D3 motion” with an attached type reference. Verify mobile behavior and approval before transfer.
- [ ] Commit as `Refine shortlisted designs and preview combinations`.

### Task 6 · Remember preferences privately

**Create** `design-aggregator/scripts/preferences.py`, `tests/test_preferences.py`. **Modify** `design-aggregator/SKILL.md`, `design-aggregator/scripts/gallery.py`, `tests/test_gallery.py`.

**Interface:** `record(scope: str, project: Path, round_id: str, screen: str, choices: dict) -> None`, `recall(project: Path, screen: str) -> dict`, `forget(project: Path, trait: str) -> None`, `cleanup(round_dir: Path) -> None`. Use private per-user storage outside the project and canonical project roots. Store scoped evidence separately from temporary round files.

- [ ] Write `test_three_distinct_rounds`, `test_project_over_global`, `test_forget` and `test_one_time_crash`. Assert duplicate votes, unopposed traits, pins and rejected alternatives add no evidence. Verify an abandoned temporary round is removed on next launch while another live round survives.
- [ ] Run `python -m unittest discover -s tests` and confirm missing preference storage fails.
- [ ] Ask once for project, global or one-time scope. Until answered use session storage. Track explicit feedback and selected combination parts by category. Infer defaults after three qualifying rounds per similar screen type. Apply project overrides and explicit constraints before inferred preferences. Give challenge 3 the same inferred default to challenge across all workers when available. Support inspection, correction and deletion including cached prompts.
- [ ] Implement resumption, cleanup on cancellation and approval after transfer, session-exit cleanup for temporary scope and abandoned-round cleanup. Limit deletion to owned round directories. Keep personal evidence out of project files and the gallery server.
- [ ] Rerun all tests and inspect a second project with the same user. Expect only globally saved traits to carry over and forgotten traits to disappear from future briefs.
- [ ] Commit as `Keep design preferences private and scoped across sessions`.

### Task 7 · Transfer the approved direction and verify continuity

**Modify** `design-aggregator/SKILL.md` and `tests/pilot.md`. **Pilot outputs** in a disposable target project include its existing theme and components, `DESIGN.md`, `AGENTS.md` and approved desktop/mobile references under `docs/design/`.

**Interface:** Consume the selected frozen preview, approved scope and project conventions. Transfer the implementation and safe references before calling cleanup. Retain the source if transfer fails.

- [ ] Add a pilot with an existing pricing section and another consumer of its cards. Record baseline screenshots and existing instructions. Require a second page in a fresh session and a failed transfer that preserves the source.
- [ ] Run the pilot before handoff instructions exist and confirm the approved references and scoped guide are missing.
- [ ] Specify how to implement the choice in the target stack, reuse components, store values in the theme, document pattern scope and link the guide from AGENTS.md. Preserve existing instructions. Ask before changes outside scope or to core interactions. Keep local overrides local. Extend the guide as reusable patterns emerge.
- [ ] Run the pilot. Verify four constrained and eight freer designs, working controls, unchanged surrounding UI and the second consumer. Add a settings page in a fresh session using the guide alone. Check that shared files reveal only approved decisions, then verify cleanup.
- [ ] Run `python -m unittest discover -s tests` and all scenarios in `tests/gallery.md` and `tests/pilot.md`. Record any runtime limitations separately from passing checks.
- [ ] Commit as `Carry approved UI decisions into existing and new pages`.
