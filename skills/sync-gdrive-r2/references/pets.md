# Pets media sync

Run from the Pets repository root. Check package.json and both engine scripts for
changes. These npm commands operate across episodes, even for a single-episode request.

## Google Drive

Read `engine/sync-gdrive.mjs`. Defaults are `projects/pets-trio` and
`${GDRIVE_REMOTE:-gdrive}:${GDRIVE_PATH:-pets-trio-daily}`.

```bash
npm run sync:up -- --dry-run
npm run sync:down -- --dry-run
```

Choose only the requested direction. Drop `-- --dry-run` to apply. The ordered rules
include shared photos, BGM and b-roll, episode covers, refs, finals, start frames
and final_check.jpg. Historically they omit scene masters and end frames.
For full keyframe coverage, preview and apply a supplemental copy with the
same source and destination (reverse for restore):

```bash
rclone copy "$src" "$dst" --include '/episodes/*/keyframes/scene_master.png' \
  --include '/episodes/*/keyframes/shot*_end.png' --dry-run -v
```

Verify with `rclone check "$src" "$dst" --one-way` using the exact ordered
`--filter` arguments from RCLONE_FILTERS. Check any supplemental copy separately
with its two includes. For a single episode narrow the roots and adjust filters.

## Public R2

Read `publish.config.json` and `engine/sync-r2.mjs`. Resolve projectId, publicEpisodes,
R2_REMOTE, R2_BUCKET and R2_PREFIX. Keep the allowlist intact unless expansion
was requested. Check every listed episode is present locally.

```bash
npm run sync:r2 -- --stage-only
npm run sync:r2 -- --dry-run
```

Both commands rebuild and prune local `tmp/r2-stage/<projectId>` using FFmpeg.
Review shared photos (included independently of the episode list), compressed
platform.mp4, selected keyframes, contact sheets, covers and refs. Missing inputs can
silently disappear from the stage. Inspect the printed target and every proposed
deletion. For a full authorized mirror run `npm run sync:r2` and verify with
`rclone check "$stage" "$dst"` using the printed stage and remote prefix.
For a scoped upload copy only the approved staged paths to matching remote paths.
