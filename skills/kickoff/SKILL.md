---
name: kickoff
description: >-
  Use this skill when the user wants to kick off a new project or major feature
  by hosting an interactive local blueprint website on an available port,
  presenting the project vision/MVP, clickable UI design prototypes, tech stack
  trade-offs, system architecture diagrams, and implementation roadmap for live
  browser review and iteration before writing production code.
---

# Kickoff: Interactive Project Blueprint Host

Build and host a zero-build, interactive local website on an automatically chosen free port so the user can visually review and iterate on a project's **idea, UI design prototype, tech stack, system architecture, and roadmap** before writing production code.

## Workflow

### 1. Clarify & Align (Fast)
- If the user's request already provides enough context (problem, target users, core features, or constraints), skip questioning and proceed directly to Step 2.
- If the idea is very brief or ambiguous, ask **at most 2–3 focused questions** (e.g., target users, primary platform/form factor, must-have constraints) before generating the blueprint.

### 2. Choose Output Directory
- Default output directory: `.blueprint/` at the root of the user's target project, unless the user specifies another location (e.g., `docs/blueprint/` or `/tmp/blueprint-<name>/`).
- When placing files inside a git repository, remind the user whether they want to add `.blueprint/` to `.gitignore` (do not modify `.gitignore` unless the user confirms).

### 3. Generate the Blueprint & Interactive Prototypes
Read [blueprint-checklist.md](./references/blueprint-checklist.md) for quality requirements before writing content.

1. Start from [template.html](./resources/template.html) and write `<output_dir>/index.html`, replacing every `{{...}}` placeholder with concrete, project-specific content (match the language the user is speaking):
   - **💡 Vision & MVP**: Problem statement, target users, core value, and MVP scope (`P0` / `P1` / `Out of Scope`).
   - **🎨 UI Prototype**: Configure `BLUEPRINT_CONFIG.prototypes` with 1–4 interactive prototype screens, and fill in concrete **Design Tokens** (color swatches, typography, spacing/radius).
   - **⚙️ Tech Stack**: Concrete stack layers, alternatives, trade-offs, and interactive stance buttons (`data-tech-item` + `data-stance="approve|adjust|question"`).
   - **🏗️ Architecture**: Valid Mermaid system architecture diagram, core sequence diagram, data model / API contract, and expected directory tree.
   - **🗺️ Roadmap**: Phased milestones with concrete deliverables.
2. Create standalone interactive HTML/CSS/JS prototype files under `<output_dir>/prototypes/` (e.g., `prototypes/home.html`, `prototypes/detail.html`, `prototypes/empty.html`).
   - Each prototype runs inside an isolated `<iframe>` in the UI Prototype tab, so give it realistic layout, interactive controls (tabs, filters, modals, form states, mock data), and responsive styling that adapts cleanly to Desktop / Tablet (768px) / Mobile (390px) viewports.

### 4. Find a Free Port & Host Locally
1. Launch the zero-dependency local server in daemon/background mode using [serve.py](./scripts/serve.py):
   ```bash
   python3 <path-to-this-skill>/scripts/serve.py serve --dir <output_dir>
   ```
   - `serve.py` automatically probes for a free port starting at `4173` (falling back to any free port), sets `Cache-Control: no-store`, and writes metadata to `<output_dir>/.server.json`.
2. Verify the server is reachable:
   - Check the stdout `BLUEPRINT_URL=http://127.0.0.1:<port>` (or run `python3 <path-to-this-skill>/scripts/serve.py status --dir <output_dir>`).
   - Confirm `curl -sI <BLUEPRINT_URL>` returns `HTTP/1.0 200` or `HTTP/1.1 200`.
3. Present the clickable `http://127.0.0.1:<port>` link to the user along with:
   - A brief summary of the 5 sections and which interactive prototype screens are included.
   - A reminder that they can click **Review Feedback** in the top-right corner of the page to collect comments/tech stances and copy Markdown feedback back to chat.

### 5. Iterate & Handoff
- When the user shares feedback (either pasted Markdown from the Feedback Drawer or direct chat comments), edit `<output_dir>/index.html` and/or `<output_dir>/prototypes/*.html` in place and bump the `{{VERSION_TAG}}` (e.g., `v1` -> `v2`).
- No server restart is required — tell the user to refresh the browser to see the updated blueprint.
- When the user finishes reviewing and wants to stop the preview server, run:
  ```bash
  python3 <path-to-this-skill>/scripts/serve.py stop --dir <output_dir>
  ```
