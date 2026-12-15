#!/usr/bin/env python3
"""Search musicdl and optionally export one selected recording."""
import argparse
from contextlib import redirect_stderr, redirect_stdout
import os
import sys
import json
from pathlib import Path
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--source", choices=["netease", "jamendo"], default="netease")
    parser.add_argument("--id", help="Exact track identifier from the same source")
    parser.add_argument("--output", type=Path, help="New .mp3 file")
    args = parser.parse_args()
    if bool(args.id) != bool(args.output):
        parser.error("Provide --id and --output together")
    if args.output and (args.output.suffix.lower() != ".mp3" or args.output.exists()):
        parser.error("Choose a new .mp3 path")

    source = args.source.capitalize() + "MusicClient"
    report = sys.stdout
    with (tempfile.TemporaryDirectory() as work, open(os.devnull, "w") as sink,
          redirect_stdout(sink), redirect_stderr(sink)):
        # musicdl creates a file logger at import time and can log request URLs.
        os.environ["XDG_STATE_HOME"] = work
        from musicdl.musicdl import MusicClient

        client = MusicClient(
            music_sources=[source],
            init_music_clients_cfg={source: {"work_dir": work, "max_retries": 1}},
            clients_threadings={source: 1},
            requests_overrides={source: {"timeout": 12}},
        )
        songs = client.search(args.query).get(source, [])
        if not songs:
            raise SystemExit("No candidates returned. Check source availability and query.")
        for song in songs:
            print(json.dumps(dict(source=song.source, id=song.identifier, title=song.song_name,
                                  artist=song.singers, album=song.album, duration=song.duration),
                             ensure_ascii=False), file=report)
        if not args.output:
            return
        chosen = [s for s in songs if s.identifier is not None and str(s.identifier) == args.id]
        if len(chosen) != 1:
            raise SystemExit("Expected one matching track. Review current candidates.")
        downloaded = client.download(chosen)
        if len(downloaded) != 1:
            raise SystemExit("Download failed")
        audio = Path(downloaded[0].save_path).resolve()
        if not audio.is_file() or Path(work).resolve() not in audio.parents:
            raise SystemExit("Missing audio or unexpected download path")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=args.output.parent) as stage:
            result = Path(stage) / "track.mp3"
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(audio),
                            "-map", "0:a:0", "-c:a", "copy" if audio.suffix.lower() == ".mp3"
                            else "libmp3lame", str(result)], check=True, stderr=subprocess.DEVNULL)
            duration = float(subprocess.check_output([
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "csv=p=0", str(result)
            ], stderr=subprocess.DEVNULL))
            if not duration > 0:
                raise SystemExit("Invalid duration")
            args.output.hardlink_to(result)
            print(f"Saved {args.output} ({duration:.2f}s)", file=report)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        sys.exit(f"Music operation failed ({type(error).__name__}). Check source, tools and output path.")
