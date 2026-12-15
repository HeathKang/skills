---
name: gflow-safe
description: Serializes Google Flow CLI calls and enforces rate limits and cooldowns when users generate or edit images, upload references, create videos or upscale with gflow-cli, Veo or Omni through Flow.
---

# Google Flow submissions

Use [the Node.js wrapper](scripts/gflow-safe.mjs) for Flow calls. Set SKILL_DIR to
this skill's absolute directory. Check status first, including any active worker.

```bash
safe="$SKILL_DIR/scripts/gflow-safe.mjs"
node "$safe" --status
node "$safe" image upload "$reference" --project "$project_id" --json
```

Use Node.js 18+ and a configured Flow CLI. Set GFLOW_BIN to an absolute executable
path to override the local gflow-nano3 or PATH lookup. Use the project's proxy
settings via GFLOW_SAFE_PROXY or GFLOW_CLI_BROWSER_PROXY. The default is the Pets
WSL proxy at http://127.0.0.1:10808. Set GFLOW_SAFE_PROXY to an empty string for
a direct connection where appropriate. Reuse one project UUID
and existing upload IDs. Check the installed CLI syntax before using new modes.

- All calls except local status share a lock and state under `~/.cache/gflow-safe/`
  on the same host and home directory. Allow 45–60 seconds after completion and
  at most 10 calls per rolling 10 minutes. For batches, schedule at most six calls
  per wave including uploads and recovery, then pause 20 minutes. Prefer a
  persistent serial worker with checkpoints. These precautions cannot guarantee acceptance.
- Exit 2 with a busy lock means another worker owns it. Check its progress. Never
  clear live locks, reset state, switch accounts or use another route to skip limits.
- Exit 10 or a detected 403/unusual activity rejection pauses calls for at least
  45 minutes. Stop the batch, report the cooldown and honor longer service limits.
- Exit 9, interruption or missing output can mean a billed job exists. Inspect the
  existing project and recover by job ID or unique match before considering a retry.
  Preserve checkpoints and stop if the outcome remains ambiguous.

For Pets Trio, follow AGENTS.md and WORKFLOW.md for separate script, scene master,
keyframe and clip reviews. Use `npm run -s flow -- "$episode" status`, then
`video` only after keyframe approval and `upscale --videos-approved` only after
clip approval. The worker uses the Antigravity wrapper path. Keep `.flow-batch/`
and check `journalctl --user -u pets-flow -n 10` on failure.

The wrapper expects text or JSON lines. It filters common credential variables
unrelated to Flow and masks recognized secrets in output, including signed URL
parameters. Use local download paths and media IDs. Never pass credentials in
arguments or publish raw CLI logs. Keep binary outputs in files.
