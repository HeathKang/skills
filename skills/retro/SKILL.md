---
name: retro
description: >-
  Lightweight, high-signal iteration retrospective. Use after completing an MVP,
  prototype, feature increment, or workflow experiment to verify proof of work,
  distill pitfalls and validated patterns, and route minimal, actionable updates
  into persistent project files (AGENTS.md, CLAUDE.md, WORKFLOW.md, or decision
  logs) without bloating global rules or adding inline code comments.
---

# Lightweight Iteration Retro

Run a fast, high-signal retrospective for the just-completed iteration. Match the user's conversation language in your response, while keeping any edits to English project docs in English unless the target file uses another language.

**Core principle:** Do NOT write a diary. Every retro must produce concrete, minimal, actionable updates to persistent project files—or explicitly conclude that nothing needs to be persisted.

## Workflow

### 1. Discover Repo Knowledge Structure
Before reflecting, quickly check what persistent documentation already exists at the repository root (and relevant subdirectories), such as:
- Global agent rules: `AGENTS.md`, `CLAUDE.md`
- Playbooks / SOPs: `WORKFLOW.md`, `RUNBOOK.md`, `docs/`
- Decision or iteration logs: `docs/decisions.md`, `decisions.jsonl`, or per-iteration `retrospective.md`

Adapt proposed updates to the repository's existing structure instead of inventing redundant files.

### 2. Proof & State Check
Ground the retro in reality:
1. Inspect what actually changed (`git status`, `git diff --stat`, or recent commits/outputs).
2. **Proof Gate:** Check whether this iteration has *real verification evidence* (passing tests, executed command output, verified build, benchmark numbers, or confirmed runtime behavior).
   - **Verified:** Briefly cite the concrete proof.
   - **Unverified:** Explicitly flag what remains unproven and ask whether to verify it before closing the iteration.

### 3. Conditional Verdict
Include this section only when applicable (skip for routine maintenance):
- **If prototype or experimental code was written:** Assess structural health honestly in 1–2 sentences:
  - **Keep & Evolve:** Clean enough to build the next iteration on.
  - **Keep with Tech Debt:** Works for now; name 1–2 specific shortcuts to clean up later.
  - **Throwaway & Rewrite:** Validated the idea, but too messy to extend; rewrite cleanly using the learnings.
- **If a workflow, tool, or pipeline experiment was run:** State the adoption verdict in 1–2 sentences:
  - **Adopt as Default SOP** / **Keep as Fallback** / **Discard**, with the measured reason.

### 4. Distill High-Signal Takeaways (Max 3–5 Items)
Review the session and diff to extract *only* high-leverage takeaways. Skip obvious fixes and one-off typos. Cover:
1. **Pitfalls & Guardrails:** Bugs, tool/API quirks, or places where the agent misunderstood intent or over-engineered.
2. **Validated Patterns:** Approaches, parameters, or workflows proven effective in this iteration that should be reused.
3. **Key Decisions:** Non-trivial technical, UX, or scope trade-offs and *why* the chosen option beat alternatives.

### 5. Route & Propose Persistent Updates
Filter every candidate through the **Fresh-Session Test**:
> *Would an agent starting a fresh session actually make a worse decision without this line?*

If the answer is no, drop it. Also follow these strict routing rules:
- **Prefer executable enforcement over prose:** If a technical pitfall keeps recurring, suggest enforcing it in code, types, tests, linters, or scripts rather than adding another prose rule.
- **Never persist lessons as inline code comments:** Do NOT add explanatory comments to source files during retro—comments silently rot and mislead agents reading the code.
- **Route to the right altitude:**
  1. **Global Hard Guardrails (`AGENTS.md` / `CLAUDE.md`):** Only cross-session invariants and high-cost red lines (1–2 lines per rule). Always check existing rules first and explicitly propose **add (`+`)**, **supersede/update (`~`)**, or **prune (`-`)** changes so global rules stay tight and contradiction-free.
  2. **Playbooks, CLI Templates & Parameters (`WORKFLOW.md` / existing `docs/` / scoped `<subdir>/AGENTS.md`):** Detailed commands, flags, blacklists, and proven multi-step recipes belong in on-demand docs—never bloat root `AGENTS.md` with long templates.
  3. **Trade-offs & Measured Benchmarks (`docs/decisions.md` or existing decision log):** Append a concise entry when a non-trivial architectural, product, or tooling decision was made:
     `- **[YYYY-MM-DD] <Decision>**: <Reason / Trade-off / Measured Evidence>`
  4. **Nothing to persist:** If this was a routine iteration with no durable lessons, say so directly.

## Output Format
Present a compact proposal in this structure, then **wait for user confirmation** before editing any files:

```text
### 1. Proof & Status
- **Changes:** <1-line summary of diff or deliverables>
- **Proof:** <Verified via ... | Unverified: missing ...>

### 2. Verdict (omit if routine maintenance)
- **Recommendation:** <Keep & Evolve | Keep with Tech Debt | Throwaway & Rewrite | Adopt as Default SOP | Keep as Fallback | Discard> — <1-sentence reason>

### 3. Distilled Takeaways
- **[Pitfall | Pattern | Decision]** <concise 1-line takeaway>

### 4. Proposed Persistent Updates
- **`<target file, e.g. AGENTS.md>`:**
  + <exact 1–2 line rule to add>
  ~ <existing rule to update -> new wording>
  - <outdated rule to prune>
- **`<target file, e.g. WORKFLOW.md or docs/decisions.md>`:**
  + <exact concise entry, or "None">
- **Executable Guard (optional):** <suggested test/script/check if a pitfall should be enforced in code, or omit>

Confirm writing these updates? (Reply to approve, adjust, or skip.)
```
