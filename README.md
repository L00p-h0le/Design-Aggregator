# Design Aggregator

Give four design skills the same brief and compare **12 working previews** of one screen or section. Open them in a local browser gallery, try the main interaction, and tell Codex which direction to build. You can also borrow parts from several designs and review the combination first.

[Install](#install-in-codex) · [Example prompt](#try-a-comparison) · [Compare and choose](#compare-and-choose) · [Preferences](#preferences-and-privacy) · [Troubleshooting](#troubleshooting)

![Twelve pricing page previews in the local gallery, arranged by skill in four columns and by design challenge in three rows](docs/images/pricing-gallery.png)

*One pricing brief for a scheduling app. The gallery shows each skill’s first take, a different layout, and a different visual direction.*

## Install in Codex

You’ll need Python 3.11 or newer, a browser, and a Codex session that can launch subagents, run local processes, and render browser previews. The gallery uses the Python standard library and plain HTML, CSS, and JavaScript.

### Install with npx

Run this from the project where you want to use Design Aggregator. The [Skills CLI](https://github.com/vercel-labs/skills) requires Node.js 22.20 or newer and npm.

```sh
npx skills add L00p-h0le/Design-Aggregator --skill design-aggregator -a codex -y
```

This installs the skill in `.agents/skills/design-aggregator/` for the current project. Add `-g` to install it for your user across projects. Omit `-y` if you want to review the install prompts.

### Install from Codex chat

You can also paste this request into Codex:

```text
$skill-installer Install the skill from https://github.com/L00p-h0le/Design-Aggregator/tree/main/design-aggregator
```

### Install the four design skills

For the full comparison, make sure Codex can also see these four skills. Each is installed separately. Skip any you already have.

| Column | Design skill | Skill ID |
| --- | --- | --- |
| A | [Anthropic Frontend Design](https://skills.sh/anthropics/skills/frontend-design) | `frontend-design` |
| B | [UI UX Pro Max](https://skills.sh/nextlevelbuilder/ui-ux-pro-max-skill/ui-ux-pro-max) | `ui-ux-pro-max` |
| C | [Design Taste](https://skills.sh/leonxlnx/taste-skill/design-taste-frontend) | `design-taste-frontend` |
| D | [Impeccable](https://skills.sh/pbakaus/impeccable/impeccable) | `impeccable` |

To install all four with the Skills CLI, run these commands in the same project. If you installed Design Aggregator globally, add `-g` to each command for the same scope.

```sh
npx skills add https://github.com/anthropics/skills --skill frontend-design -a codex
npx skills add https://github.com/nextlevelbuilder/ui-ux-pro-max-skill --skill ui-ux-pro-max -a codex
npx skills add https://github.com/leonxlnx/taste-skill --skill design-taste-frontend -a codex
npx skills add https://github.com/pbakaus/impeccable --skill impeccable -a codex
```

If you're working from a clone, you can also copy the entire [design-aggregator](design-aggregator/) folder into `.agents/skills/` in the target project. The resulting path should be `.agents/skills/design-aggregator/SKILL.md`. Restart Codex if the skill doesn't appear. See [Codex skill discovery](https://developers.openai.com/codex/skills/) for other installation locations.

## Try a comparison

Open the project you want to work on in Codex. The skill runs only when you invoke it explicitly. Here's a [sample brief](tests/pilot.md) you can paste into chat:

```text
$design-aggregator Compare pricing pages for a studio scheduling app.
Owners need to choose between Solo, Studio, and Agency.
Monthly prices are $12, $36, and $90. Annual totals are $120, $360,
and $900. Make the billing switch work and confirm the selected plan
locally. Show me the options before changing the app.
```

For an existing project, specify the boundary. For example, “$design-aggregator Redesign only the pricing cards. Keep our header, footer, plan data, and checkout behavior.” The gallery can show **Current** alongside the alternatives.

Codex opens a local gallery and gives you its URL. Previews appear individually as they're ready. You can start comparing immediately.

### Read the grid

Each column belongs to one skill. Each row asks a different question.

| Row | Challenge | What to compare |
| --- | --- | --- |
| 1 | Project baseline | How does each skill solve the task using the existing design system? For a new project each skill establishes a starting point. |
| 2 | Layout exploration | What if the user started somewhere else? Each skill changes the layout, palette, typography, and illustration style around a new task flow. |
| 3 | Visual exploration | How far can the look change? Each skill starts with a new visual idea and reworks the composition, palette, typography, and artwork to differ from both earlier rows. |

For example, a black wallet page can keep its header and footer while the hero explores a sky-blue background or an illustrated cream layout. Explicit requirements such as “keep our brand colors” apply to all twelve previews. Learned preferences guide the first row.

All four workers get the same brief, sample data, constraints, model settings, and viewport sizes. They work independently, up to four at once. The rest queue until a slot opens.

**How variety works.** Row 1 compares the skills directly. For rows 2 and 3, everyone sees the same table of eight distinct layout and motion assignments. The assignments shuffle each round so a skill can try different approaches over time. For example, one preview might expand an index in place while another turns pages horizontally. Ask for “strict comparison” to let each skill choose freely and keep cross-skill matches.

The gallery automatically marks identical desktop thumbnails. Codex also compares layouts at the requested sizes and replays animations to spot repeated effects. It labels overlaps and can retry one exploratory preview per skill in the first round, even when the match comes from another skill. The original stays available until a replacement succeeds.

### Compare and choose

**Exploration is desktop-only by default** (1440 × 900). To preview mobile too, say “Include mobile in this comparison” or “Show me C2 on mobile.” Only the requested previews get a mobile layout and browser checks. The approved build always includes desktop and mobile testing.

Click a preview to try it. **Pin** two or three designs and select **Compare**. Use **Link scroll** to compare the same point on each page or **Replay motion** to revisit an animation. **Mobile** appears when all selected designs include it. On narrow screens, switch between pinned designs.

Use **Copy shortlist** and paste the IDs into chat. `R1-C2` means round 1, Design Taste, second challenge. Pins are only for comparison. You decide what to build and what to remember in chat. **Current** stays out of the copied IDs.

| What you want | What to say in chat | What happens next |
| --- | --- | --- |
| Refine one favorite | “Give me three variations of R1-C2 with a more compact header.” | The original skill makes three variations. |
| Keep several candidates | “Refine R1-A1 and R1-D3 for mobile.” | Each gets one variation from its original skill. |
| Change direction | “No favorites. Try again with a comparison table.” | Each skill makes one fresh design. |
| Combine parts | “Start with R1-C2. Borrow R1-A1’s billing switch and match the headings in this screenshot.” | You get one combined preview to approve. |
| Start building | “Build R1-C2.” | Codex freezes the gallery, stops outstanding work, and implements that choice. |

Earlier previews stay available as you iterate. Use the full ID when returning to an earlier round. Describe motion or point to a live preview when a screenshot can't show the behavior.

## What happens after approval

Codex implements the approved screen or section in your project's stack. It reuses shared components, checks the result against the chosen preview and tests the responsive implementation on desktop and mobile. A local redesign stays within its approved boundary. Changes to other pages or core interactions require your approval.

The project keeps reusable decisions in `DESIGN.md`, a short pointer in `AGENTS.md`, and approved desktop and mobile screenshots in `docs/design/`. Later page requests can follow those decisions without launching another comparison. If the transfer fails, keep the gallery running so you can retry.

## Preferences and privacy

At the first selection, choose **this project**, **across projects**, or **just this time**. Project and global preferences stay in your private user directory. Only approved design decisions and safe references go into the product repository.

- Explicit feedback takes effect immediately. For example, if you choose a sidebar over a top bar in three separate dashboard comparisons, the skill can start favoring sidebars. A round where every design used a sidebar contributes no vote. Skipping a design is neutral.
- Project decisions and current requirements take priority. Ask “What have you learned about my dashboard layouts?” or “Forget my preference for serif headings” to inspect or change the evidence.
- The local server listens on `127.0.0.1`. Codex workers receive the project context and sample data in the shared brief. Use safe examples and omit secrets.
- Private storage defaults to `%LOCALAPPDATA%\design-aggregator` on Windows or `~/.local/share/design-aggregator` elsewhere. Set `DESIGN_AGGREGATOR_HOME` outside the project to change it for all processes.

## Troubleshooting

| Symptom | What to do |
| --- | --- |
| A skill is missing | Install the named skill and retry, or ask for a partial comparison. |
| A preview is taking a while | Ask for the ready count and worker status. You can wait, retry missing slots, or build from a ready preview. Silence alone doesn't trigger a restart. |
| The browser didn't open | Open the loopback URL printed by Codex. Keep the gallery process running. If worker shells can't reach it, ask Codex to use `--queue` for control commands and publishing. |
| The session stopped | Ask Codex to resume a saved, unfinished round. One-time rounds are temporary. After cancellation or a successful handoff, the private round is removed. |
| An action needs a backend | Preview the state with sample data and native HTML/CSS controls. The gallery blocks remote calls and custom preview scripts. Codex connects real actions during implementation. |

## Development

From the repository root, run the tests and inspect the gallery CLI:

```sh
python -m unittest discover -s tests
python design-aggregator/scripts/gallery.py --help
```

Running `gallery.py start` alone opens an empty gallery. Invoke `$design-aggregator` in Codex to dispatch the workers.

- [Skill instructions](design-aggregator/SKILL.md) and [worker brief](design-aggregator/references/worker.md)
- [Gallery browser checks](tests/gallery.md) and [end-to-end pilot](tests/pilot.md)
- [Design spec](docs/superpowers/specs/2026-12-26-design-aggregator-design.md) and [implementation plan](docs/superpowers/plans/2026-12-26-design-aggregator.md)
