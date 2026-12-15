---
name: music-dl
description: Searches for songs and instrumental background music with musicdl and downloads a selected recording when a user requests music, BGM sourcing, or a track for a video edit.
---

# Find and download music

Check the project's existing music library first. Match the requested recording, artist,
version and duration. For a recommendation or search, stop at the shortlist.

Use [music_dl.py](scripts/music_dl.py) with Python 3.10+ in the musicdl environment
(tested with 2.14.2). Export needs FFmpeg and ffprobe. For a uv tool installation
(`uv tool install musicdl`), set SKILL_DIR to this skill's absolute directory and run:

```bash
py="$(uv tool dir)/musicdl/bin/python"
script="$SKILL_DIR/scripts/music_dl.py"
"$py" "$script" "gentle piano" --source jamendo
"$py" "$script" "gentle piano" --source jamendo --id "$track_id" --output "$bgm_dir/gentle-piano.mp3"
```

- Use `netease` (default) or `jamendo`. Search one at a time with a 12-second request
  timeout. Check errors before changing queries. Respect any source specified by the user.
- For a requested download, set `track_id` from a matching result and repeat the same
  source and query. Resolve ambiguous versions before downloading. Use material the user
  may download. Check usage terms and attribution separately before publication.
- Set `bgm_dir` to the project's audio folder. Export preserves MP3 audio or encodes
  other formats to MP3. Report artist, title, source, ID, path, measured length and any
  license uncertainty. Check for previews or vocals by listening when possible.

For Pets Trio, use `projects/pets-trio/shared/bgm/`. Prefer real instrumental tracks.
If mixing is requested, keep the original effects-only master, start music around
0.18–0.22 gain under the effects and check the mix. For recommendations, include
style, BPM and cue times matched to the cut. Label estimates.

Use plain search terms. Keep credentials and signed URLs out of queries and
filenames. The helper suppresses library console output and directs musicdl's
Linux XDG state logs to temporary storage. Report sanitized errors only.
