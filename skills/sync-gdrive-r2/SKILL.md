---
name: sync-gdrive-r2
description: Previews, runs and verifies rclone transfers for Google Drive backups or restores and Cloudflare R2 media publishing when a user requests a project sync, upload, or recovery.
---

# Sync project assets

1. Identify the requested destination(s), direction, scope and whether the target is
   public. Read project scripts, filters, publish configuration and environment overrides.
   Check remote names with `rclone listremotes`. Keep credentials out of reports.
   For Pets, follow [the project commands and coverage checks](references/pets.md).
2. Prefer the project's sync commands when they cover exactly the requested files.
   Otherwise use explicit source and destination paths and an ordered filter file
   ending with `- *`. Preserve relative paths. For a single object use `copyto`.
3. Preview each transfer first. Drive backups and restores normally use `copy`,
   which can overwrite changed files. Check conflicts before restoring. For public R2,
   stage only approved files and inspect the staged inventory. Use `sync` only for
   an intended mirror of a dedicated prefix. Stop on an empty or incomplete stage,
   unrelated files, unexpected deletions or an ambiguous destination.
4. Report the plan for preview-only requests. Otherwise apply the reviewed operation
   within authorization, resolving unexpected overwrites or removals first. Recheck
   if inputs changed. Verify each destination separately.

Example for a filtered backup with shell variables resolved from project settings:

```bash
rclone copy "$src" "$dst" --filter-from "$rules" --dry-run -v
rclone copy "$src" "$dst" --filter-from "$rules" --transfers 2
rclone check "$src" "$dst" --filter-from "$rules" --one-way
```

For a mirror, check the stage against the prefix without `--one-way` to catch extras.
Report target, scope, skipped files, changes, deletions and verification limits. If
hashes are unavailable, distinguish size checks from content verification. Check
public delivery separately when requested.

Use configured rclone remote names. Avoid dumping the configuration, HTTP
headers, signed links or debug bodies. Inspect the actual upload list for
credential files and logs, including within recursively copied media folders.
Git ignore rules do not control rclone.
