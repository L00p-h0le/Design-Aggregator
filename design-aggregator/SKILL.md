---
name: design-aggregator
description: Compare working designs for one screen or section when the user explicitly invokes $design-aggregator.
---

# Design Aggregator

Start exploration only on explicit invocation. For ordinary page requests
follow the approved project design. Resume by reopening the active gallery.
Start another full round only when requested.

## Prepare a private comparison

Read project instructions, DESIGN.md, theme, shared components and relevant
pages. Identify the audience, task, exact boundary, required content and
behavior. Ask only about gaps that materially affect the comparison. For
section work capture the existing page as a reference and fix its surroundings.

Resolve installed SKILL.md files by name from the session skill inventory.
Use A frontend-design, B ui-ux-pro-max, C design-taste-frontend, D impeccable.
Record resolved paths and package versions (or file SHA-256 for unversioned
installs) and the common model and settings in private ROUND/run.json.
If a skill is missing, name it and offer setup and retry or a partial run.

Run from this skill directory in a background process:

    python scripts/gallery.py start

For section work append --current PATH to start. PATH is the sanitized
reference directory with index.html, thumb.png and optional local assets/.

Keep the printed temporary ROUND path private. Give the user the loopback
URL. Save ROUND/snapshot.json with scope, audience, fixed requirements,
project context, applicable preferences, sample data, simulated actions,
shared preview requirements and desktop/mobile sizes (default 1440×900 and
390×844). Copy approved local input assets into ROUND/inputs and reference
their absolute paths. Omit secrets and unrelated project data. Freeze inputs
before launch. Run once:

    python scripts/gallery.py prepare ROUND ROUND/snapshot.json

## Dispatch

Check free agent capacity and available models. Launch four independent
Codex workers concurrently when possible. Queue excess assignments in chat,
report actual concurrency and queued letters, and launch the next when a
slot opens. Use fresh contexts (fork_turns=none), identical model, reasoning,
tool access and settings. Never include sibling conversations or designs.
Use one JSON line per worker from prepare. Send this verbatim with only
ASSIGNMENT replaced by that line (resolve GALLERY once to the absolute
scripts/gallery.py path for everyone):

If worker shells cannot reach the server, append --queue to the publish
command in the template for every assignment before dispatch.

    Assignment: ASSIGNMENT
    Read the assigned brief JSON locally and follow its prompt and snapshot.
    Use the assigned skill and outputs in order. For each output the parent
    directory name is SLOT, its own name is ATTEMPT and the parent of SLOT
    is ROUND. Substitute those values in python "GALLERY" publish "ROUND" SLOT ATTEMPT.

Save the exact common dispatch template with GALLERY resolved in run.json.
Record starts, finishes and queue changes there. Monitor worker status and
published slots. Report readiness and known failures. Silence alone leaves
work pending. Apply no time or token cutoff. Keep the gallery running while
the user compares designs and gives feedback in chat.

## Recovery and variety

Run these commands via python scripts/gallery.py. If shells cannot reach
the server over loopback, append --queue to all control commands including
the shared publish template. This uses the private round directory. Check
the gallery and ROUND/records/SLOT.json if a reply is missing. Confirm the
server is live before repeating any request. Never restart it over the round.

- Use queued ROUND SLOT "Waiting for capacity" for each waiting slot and
  pending ROUND SLOT "Started" when dispatched. On a partial run use
  failed ROUND SLOT "Missing skill NAME" for each unavailable output.
- Check agent status, records and attempt files on silence. If uncertain,
  report ready count and offer wait, manual retry of missing slots or
  build from available results. Never restart automatically for silence.
- For confirmed broken or abandoned work use retry ROUND SLOT repair once.
  For user-directed retries use retry ROUND SLOT manual. Dispatch only
  after success to ROUND/SLOT/NUMBER using the printed number, same skill,
  brief and settings. Explicitly limit the assignment to this one output
  and original challenge. Include the specific defect to fix. Record each
  decision in run.json. On failure use failed ROUND SLOT "Short reason".
  A completed original stays open during and after a failed replacement.
- Prioritize working results. In the first round visually compare the first
  focal point, content arrangement and task path at both widths. For a
  repeated layout within a skill use retry ROUND SLOT duplicate once per
  letter. Tell that skill which arrangement or path to rethink. Keep similar
  designs across skills and use label ROUND SLOT "Similar to B2" on each
  with its actual counterpart. Keep sibling work private.
- On build selection or cancellation stop dispatch, run freeze ROUND and
  verify success before using the chosen record. Stop outstanding workers
  and clear queued assignments. Confirm the selected attempt matches the
  preview the user saw if a replacement arrived during selection.

## Iterate in chat

Pins are comparison only. Take typed IDs, pasted shortlists, descriptions
and screenshots. Resolve bare IDs against the active round first. Look up
earlier results in ROUND/index.json by full ID (C2 in round one is R1-C2).
Ask only when the base or borrowed parts are ambiguous. For an explicit
build choice freeze the whole gallery immediately and follow selection above.

Save the full revised snapshot with feedback and approved local references
under a new private filename. Use the original ROUND path for refine and
freeze. Use qualified IDs from the index. Append --queue as needed.

    python scripts/gallery.py refine ROUND SNAPSHOT R1-C2
    python scripts/gallery.py refine ROUND SNAPSHOT R1-C2 R1-A1
    python scripts/gallery.py refine ROUND SNAPSHOT
    python scripts/gallery.py refine ROUND SNAPSHOT R1-C2 R1-A1 R1-D3 --combine

Run only the requested case. One favorite gets three variations by its
original skill. Several get one each. No favorites gets one fresh take per
skill. Dispatch the printed assignments with their new briefs using the same
template and settings. Keep logs in each new round's run.json. Use the output
parent paths for controls, e.g. publish ROUND/R2 R2-C2 1. Keep earlier
previews open in the same gallery.

For a combination put the base first. Specify each borrowed part in the
snapshot, e.g. C2 with A1 navigation, D3 motion and attached type sample.
Use images for visible details and a working reference or description for
motion. Preserve everything else from the base. Check one combined result
(e.g. R2-C4) for responsive layout, style, interaction and motion at both
widths. Show its ID and gallery URL and wait for explicit build approval.
