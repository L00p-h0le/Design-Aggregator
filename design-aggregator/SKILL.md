---
name: design-aggregator
description: Compare working designs for one screen or section when the user explicitly invokes $design-aggregator.
---

# Design Aggregator

Start exploration only on explicit invocation. For ordinary page requests
follow the approved project design. Resume by reopening the active gallery.
Start another full round only when requested.

For a first run, open the target project in Codex with Python 3.11+ and
subagents available. Try “$design-aggregator Compare pricing sections for
studio owners. Keep our billing switch.” Open the local gallery, pin choices
and paste IDs in chat. Say “Build R1-C2” to approve that exact preview.

## Prepare a private comparison

Read project instructions, DESIGN.md, theme, shared components and relevant
pages. Identify the audience, task, exact boundary, required content and
behavior. Ask only about gaps that materially affect the comparison. For
section work capture the existing page as a reference and keep its surroundings fixed.

Separate the existing design from hard requirements in the shared snapshot.
Record the current layout, palette, typography and artwork as the baseline for
row 1 only. Keep required content, behavior, accessibility, explicit user
constraints and binding project rules in every row. For example, a black
header and footer can stay fixed while the hero explores a light or saturated
background. Don't turn observed theme values into mandatory hero styles.

Rows 2 and 3 each explore layout, dominant palette, typography and illustration
style inside the boundary. Row 2 starts with task structure, row 3 with art
direction. Both must differ from row 1 and each other wherever allowed.
If a requirement limits variety, state the limit and explore the free choices.
Every worker receives the same brief. By default prepare shuffles eight
layout and motion pairs across the exploratory slots in snapshot.exploration.
Row 1 stays unassigned. Check the generated brief before dispatch. Tell the
user which directions were assigned when comparing results. For a request
to compare skills without assigned directions, set "comparison": "strict"
in the snapshot. Carry that setting into fresh takes. Explicit directions
and locked behavior always win.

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
URL. Associate the round and recall preferences as described below.
Save ROUND/snapshot.json with scope, audience, fixed requirements,
project context, applicable preferences, sample data, simulated actions,
shared preview requirements and "viewports": [[1440, 900]].
Explore desktop only by default. Skip mobile layout work, captures and
checks for every prototype, including Current, retries, combinations and
refinements. Only when the user explicitly requests mobile prototyping,
include "viewports": [[1440, 900], [390, 844]] for the requested previews
and test both. Honor custom sizes. Do not infer opt-in from the existing
site, remembered taste or production requirements. Do not ask routinely.
Copy approved local input assets into ROUND/inputs and reference
their absolute paths. Omit secrets and unrelated project data. Freeze inputs
before launch. Run once:

    python scripts/gallery.py prepare ROUND ROUND/snapshot.json

## Private preferences

From scripts/ use Python with `from pathlib import Path` and
`import preferences as p`. Use absolute Path values for project (repository
root) and folder (printed ROUND). Keep the private home outside the product,
by default under LOCALAPPDATA or ~/.local/share. For tests or a different
private location set DESIGN_AGGREGATOR_HOME consistently across processes.
Serialize edits in chat. Never pass history, scope decisions or the store
path to workers or the browser.

Call `p.associate(folder, project)` then `p.recall(project, screen)` before
each brief, using a stable screen type such as "product-list". Apply current
requirements and approved decisions first, then explicit likes and dislikes,
then inferred defaults. Resolve conflicts in favor of project over global.
Give all workers identical applicable constraints and the same single
inferred default for challenge 3 to question, if available. Learned defaults
guide row 1; they must not lock the look of rows 2 and 3. Keep prompt
caches in snapshot.json, snapshot-R2.json etc. and generated briefs only.

At first selection, if scope is unset ask once whether to remember here
(project), across projects (global) or just this time (one-time). Until
answered and for one-time, keep feedback only in the active round. When
switching from saved to one-time run python scripts/gallery.py one-time ROUND
(append --queue if needed) before collecting any temporary feedback. Verify
.saved is gone and use the temporary choice for the rest of this session. Honor
scope changes. For project or global run save ROUND via gallery.py (append
--queue if needed) and record evidence from chat using, for example,

    p.record(scope, project, folder.name + "/R1", screen, {
        "likes": {"typography": "serif headings"},
        "dislikes": {"motion": "bounce"},
        "selected": {"navigation": "rail"},
        "alternatives": {"navigation": ["top bar"]}})

Use a unique round identity per comparison, reusing it for edits. Collect
layout, navigation, flow, typography, palette and motion separately. Include
only actual selected parts and real competing options. Pins and skipped
alternatives are neutral. Record explicit feedback immediately, even with
no selection. Three distinct opposed choices establish a default.

On request inspect with p.inspect(project). To correct or forget, identify
the exact trait and explain which project and global entries it affects.
Call p.forget(project, trait) for that value or category, or "*" to clear
this project's memory and all global evidence when requested. Record any
correction in the requested scope. Clear matching session notes, re-read
preferences and rebuild affected snapshots before dispatch. Keep existing
renders and approved product work intact.

## Round lifetime

Reopen the live URL for an unfinished comparison. If stopped, use
python scripts/gallery.py resume ROUND only for a saved unfinished round.
Check private run.json and worker status before continuing. Keep one-time
and undecided sessions temporary. Stop their gallery process on session
exit. A hard crash leaves temporary rounds for cleanup on next start.
After freezing and stopping workers, run python scripts/gallery.py cancel
ROUND for cancellation, or complete ROUND only after approved work has
transferred successfully. Confirm the folder is gone. Apply this to all scopes.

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
- Review variety as previews arrive and again after replacements. Compare
  the rendered area at the requested sizes, ignoring the fixed shell, required copy
  and locked brand elements. Check focal point and task path, dominant
  surfaces and contrast, type hierarchy, and illustration subject and style.
  The gallery detects identical first-round thumbnails. Visually flag near
  repeats too: the same layout with cosmetic changes, or the same palette
  and signature artwork with rearranged copy. A shared accent alone is fine.
- Flag every affected card, including matches across skills. For example,
  run label ROUND A2 "Similar to B2: mint background and pixel key" and
  label ROUND B2 "Similar to A2: mint background and pixel key". Group
  multiple matches in one short label per card. Use label ROUND SLOT "-"
  to clear obsolete labels.
- Compare all exploratory slots across rows and skills. Replay motion, scroll
  through the page and trigger the main interaction at the requested sizes. Compare
  the moving subject, path and trigger separately from layout. Flag repeated
  signature motion even on different layouts (e.g. B2 and D3 both rotate
  wire rings). Ignore routine transitions. Record observed layout, motion
  and matches per slot in run.json. Review earlier rows again when late
  previews arrive. Never infer motion from a thumbnail.
- For repeats within or across skills in round one, preserve baselines,
  user favorites and the strongest example of each group. In strict mode
  only label cross-skill matches. Otherwise, for each redundant alternative
  prioritize repeated task paths over motion-only overlaps and use
  retry ROUND SLOT duplicate on the weaker exploratory slot once per skill.
  Keep its challenge and inputs. Name the repeated traits and require a new
  treatment on the affected dimensions only. For example, keep the layout
  but replace orbiting rings with a type reveal. If the assigned direction
  caused the overlap, override it with an unused direction for that retry.
  Never show a worker sibling previews.
  Keep the original available until a working replacement arrives. Recheck
  both sides and relabel any remaining repeats without another automatic
  attempt. Flag repeats in fresh takes too; preserve deliberate similarities
  in user-directed refinements and combinations.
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

Set viewports for the requested scope of each new round. Keep desktop only
unless the user's mobile request covers that round. A request for mobile
on one favorite applies only to that refinement. Reuse the original brief
for retries. Save the full revised snapshot with feedback and approved local references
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
(e.g. R2-C4) for layout, style, interaction and motion at each requested
size. Show its ID and gallery URL and wait for explicit build approval.

## Build the approved design

After explicit approval and freeze, look up the full ID in ROUND/index.json.
For R1-C2 read ROUND/records/C2.json. For R2-C4 read ROUND/R2/records/R2-C4.json.
Check status ready and matching slot, attempt and preview in the index,
record and gallery /manifest.json. Open the recorded preview on the live
gallery origin (e.g. /R2-C4/1/index.html). Use this frozen rendering and
its served assets as the source, never a worker's writable directory.
If missing or inconsistent, stop and resolve the selection with the user.

Implement the approved boundary in the target stack using existing components,
data and behavior. Keep exact values in theme code and section overrides under
the section root. Ask before altering core interactions or other pages.
Always implement responsive behavior after approval. Build and test desktop
and mobile (default 1440×900 and 390×844), including controls and motion.
Run project checks. Compare against the frozen preview at its supplied sizes.
When only desktop was explored, adapt the approved hierarchy, navigation and
interactions to mobile in product code and verify touch targets and overflow.
Verify surrounding UI and another consumer of each affected shared
component against baseline.

Capture the approved desktop and mobile views with safe sample content under
docs/design/ using scoped names. Check images for private content and exclude
gallery chrome. Update DESIGN.md with approved reusable decisions, scope,
local exceptions, component paths and reference links. Preserve existing
instructions and add a short UI rule to AGENTS.md naming actual components
and their locations. Adapt this example for future sessions:

> Before UI work, compare [DESIGN.md](DESIGN.md) with the theme and shared
> components in src/components/. Resolve meaningful conflicts first. Reuse
> patterns within their documented scope. Extend the guide alongside new
> patterns. Ask before changing unrelated pages or core interactions.

Review all shared changes for private data. Exclude prompts, feedback, logs,
personal preferences, local paths and rejected options. Open both references
and check the guide links before running python scripts/gallery.py complete ROUND.
On transfer or verification failure report the blocked step and keep the
frozen gallery open for retry in this session. Do not complete or cancel.
Explain temporary session lifetime before exit.
