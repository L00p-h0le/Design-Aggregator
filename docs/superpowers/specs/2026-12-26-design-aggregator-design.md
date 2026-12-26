# Design Aggregator • v1

Approved · 26 December 2026 · Working name: Design Aggregator

## Purpose

Help someone who can recognize a good design more easily than describe it. Give them twelve working interpretations of their own brief, let them choose or combine what works, then carry that direction into the product across sessions. A successful round ends with a decision the user can build on.

## Entry and scope

Only an explicit invocation of the skill starts exploration. A routine request to build a page follows the project's approved design. On resuming an existing round, reopen its gallery. Start a fresh full round only on request.

Read project instructions, the current theme, shared components, relevant pages and any DESIGN.md. Establish one representative screen or the exact requested section, the audience, the main task, required content, assets, interactions and fixed constraints. Ask only if a missing answer would materially change the comparison. For a local redesign, capture the current view as an extra reference and keep the surrounding page fixed.

## One brief, four independent workers

Prepare one shared snapshot of the brief, assets, sample data, project context, applicable preferences, viewport sizes and preview requirements. Use the same model, settings and verbatim task instructions for each worker. Only the assigned skill and output location differ. Record the shared prompt and skill versions locally for inspection. Keep other workers' outputs out of each worker's context.

Target four concurrent subagents in Codex, one per installed skill. Check available worker capacity at launch. If fewer than four can run, queue the remaining workers as slots open and show queued status. Report reduced concurrency in the pilot. Each works in an isolated directory, produces its three previews sequentially and publishes each as soon as it passes its checks. Keep the product code untouched during exploration.

| Challenge | A · Anthropic Frontend Design | B · UI UX Pro Max | C · Design Taste | D · Impeccable |
| --- | --- | --- | --- | --- |
| 1 · Native direction | A1 | B1 | C1 | D1 |
| 2 · Different structure | A2 | B2 | C2 | D2 |
| 3 · Different visual direction | A3 | B3 | C3 | D3 |

1. For new work, choose the strongest interpretation freely. In existing projects, use the current system for this preview.
2. Change the composition, information hierarchy or how the main task starts. A pricing grid could become a guided plan selector.
3. Explore another visual language through composition, typography and treatment. A palette swap alone is insufficient.

For existing work, challenges 2 and 3 can rethink only the requested area. This gives four within-system options and eight freer options. All twelve respect explicit requirements, accessibility, required behavior and the surrounding page.

Each preview is one responsive working screen with the main interaction, representative states and replayable motion where relevant. Use local sample data and simulate external actions. For example, a billing toggle changes displayed prices without starting a purchase.

## Live local gallery

Open a loopback-only gallery in a browser tab at launch. Use a private per-round directory outside the tracked project. Serve only preview assets and gallery data, with isolated preview frames. Keep preference files, source prompts and other project files outside the served tree.

Each worker renders its preview, checks the main interaction and desktop/mobile layouts, saves a thumbnail and publishes a ready marker last. The gallery polls every two seconds. Update only changed slots, preserve scroll position, pins and live interaction state, and keep the slot ID stable through retries. Load working previews on demand. Persist pins locally across refreshes for the round.

The gallery shows the ready count, skill names, challenge labels and pending, ready or failed slots. Let users open one full-size preview, pin two or three for comparison, switch viewport widths, link scrolling, replay motion and copy the shortlist as text. On narrow screens allow switching between pinned designs at the same width. Keep the current page available beside redesigns.

## Choosing and iterating

The user pastes IDs into chat, describes a choice or attaches screenshots. Pins alone have no approval or learning effect. Resolve IDs against the active round, retaining earlier favorites with unambiguous round labels. Ask only when the intended base or borrowed parts are unclear.

- **Pick one.** An explicit choice to build approves that direction. Stop outstanding generation and start implementation.
- **Combine.** For “C2 with A1's navigation and D3's motion,” keep C2 for everything else. Reconcile responsive behavior, styles and interactions in one working preview. Check desktop and mobile and wait for approval. Screenshots guide visible details. Use a live reference or description for motion.
- **Explore further.** Use the shortlist supplied in chat. One favorite gets three variations from its original skill. Several get one each from their original skills. With none, each skill makes one fresh take on the same revised brief. Preserve earlier designs and assign new IDs. Repeat until the user chooses.

## Variety and recovery

Compare rendered previews for their first focal point, arrangement of content and route through the task. If one skill repeats its own layout, give it one targeted replacement attempt per initial round using the same rule for all four. Keep the original available if the replacement fails. Label convergence across skills and retain those designs. Never feed another skill's output into the initial comparison.

Retry a broken preview once, prioritizing a working result over variety. Check worker status and published files before restarting missing work. Silence alone leaves a slot pending. If progress is uncertain, show the ready count and let the user wait, retry missing slots or build. Give each slot one active publisher so late results cannot overwrite a retry or an approved choice. Preserve completed work on failure and label missing slots with the reason when known. If a skill is unavailable, identify it and offer to proceed with available skills or retry after setup.

No token caps, token accounting, time cutoff or budget reserve in v1. Keep work focused by preparing shared inputs once and rendering only the requested area.

## Private preference memory

At the first selection, ask once whether to remember preferences for this project, across this user's projects, or use them once. Default to no persistent storage until the user chooses. Keep the scope setting and preference history in user-local storage outside the repository. Key project records by local project root. Keep screenshots and raw feedback out of shared design notes.

Record explicit likes and dislikes immediately within the chosen scope. Track layout, navigation, flow, typography, palette and motion separately. Count a chosen trait at most once per round and only when a genuine alternative existed. For combinations, count the parts actually chosen. Passing over a preview is neutral. Promote repeated choices silently and allow users to inspect, correct or forget preferences in chat.

Proposed starting rule: three qualifying rounds for a similar screen type establish a default. Let challenge 3 test one inferred preference across all four skills when possible. Explicit dislikes and fixed requirements always apply. Current instructions and approved project decisions outrank inferred taste. Project-specific preferences outrank general ones. Review the threshold and exploration rule after the pilot.

### Lifetime of private data

Keep the gallery available during exploration, including refreshes and resuming an unfinished round. For one-time use or undecided scope, keep the brief, pins and previews in temporary storage only for the active session. Clear them on approval after transferring the chosen design, on cancellation or on session exit. Clean up abandoned temporary rounds on next launch. Apply the same cleanup to saved-scope rounds on approval or cancellation. Remember only preference evidence and scope between completed rounds. Forgetting removes the relevant evidence and inferred defaults, clears cached prompts containing them and excludes them from future briefs. Existing renders and approved product code do not change.

## Building and continuity

Use the approved preview as the visual reference. Implement it in the project's existing stack, reusing the theme and shared components. Keep exact styling values in code. Record reusable decisions, their scope and component locations in DESIGN.md. Save approved desktop and mobile references with safe sample content. Add a short UI instruction to AGENTS.md pointing to the design guide and components while preserving existing instructions. Share only approved product decisions and references.

On future UI work, read the guide and compare it with current code. Resolve meaningful conflicts before propagating them. Extend the system for new patterns and update the guide alongside the code. Ask before changing existing pages outside scope or altering a core interaction. For a section redesign, scope overrides locally, document the boundary and check another consumer of any affected shared component.

## Approaches considered

| Decision | Chosen approach and tradeoff | Alternatives considered |
| --- | --- | --- |
| Breadth | Three working screens per skill show range at higher generation cost. | One per skill gives a faster scan. Refining only a winner narrows exploration early. |
| Comparison | A local gallery with polling, pins and chat feedback keeps previews interactive and selection simple. | Static images hide motion. Browser component picking requires extra selection and mapping logic. |
| Iteration | Follow the shortlist to focus later work. | Repeating all twelve gives more breadth but repeats work after a preference emerges. |
| Memory | Private preferences plus shared approved decisions protect individual taste while keeping team UI consistent. | Repository-wide taste records expose personal choices. Session-only context loses continuity. |

## Acceptance checks

1. Run all four skills on the same new-screen brief. Verify matching inputs, overlapping execution, twelve working previews and the main interaction at both widths. Compare two while others run and confirm later arrivals preserve state. Refresh and recover pins.
2. Exercise a repeated layout, a broken preview and a quiet worker. Verify bounded retries, preserved results, visible status and no late overwrites. Choose early and confirm work stops.
3. Copy a shortlist, combine parts using chat and a screenshot, approve the result and build. Check all three shortlist paths and stable earlier references.
4. Redesign one section in an existing project. Verify the 4/8 split, surrounding content, mobile behavior and another page using the same components.
5. Start a fresh session and add a page without invoking the skill. Verify design continuity and no gallery launch. Check that a teammate receives only approved decisions. Exercise private scope, repeated choices, forgetting and one-time use.

The builder can choose the local server implementation, file formats and rendering tools. Validate parallel publishing and browser access first. Live updates, recovery and design quality remain untested.
