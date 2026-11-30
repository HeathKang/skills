#!/usr/bin/env python3
"""Zero-dependency local HTTP server for kickoff blueprint previews.

Automatically finds a free port, disables browser caching so edits appear
immediately on refresh, and records server metadata in <dir>/.server.json.
"""

from __future__ import annotations

import argparse
import datetime
import functools
import http.server
import json
import os
import signal
import sys
import time
from pathlib import Path

META_FILENAME = ".server.json"


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP handler that disables caching and silences routine logs unless verbose."""

    verbose_logs = False

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, format: str, *args: object) -> None:
        if self.verbose_logs:
            super().log_message(format, *args)


class ReusableThreadingHTTPServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def meta_path_for(directory: Path) -> Path:
    return directory / META_FILENAME


def is_pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def read_meta(directory: Path) -> dict | None:
    path = meta_path_for(directory)
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def cleanup_meta(directory: Path, expected_pid: int | None = None) -> None:
    path = meta_path_for(directory)
    if not path.is_file():
        return
    if expected_pid is not None:
        meta = read_meta(directory)
        if meta and meta.get("pid") != expected_pid:
            return
    try:
        path.unlink()
    except OSError:
        pass


def bind_server(
    host: str,
    start_port: int,
    handler_cls: type[http.server.BaseHTTPRequestHandler],
    max_tries: int = 100,
) -> ReusableThreadingHTTPServer:
    """Bind to the first available port starting from start_port, falling back to OS ephemeral port."""
    for offset in range(max_tries):
        candidate = start_port + offset
        if candidate > 65535:
            break
        try:
            return ReusableThreadingHTTPServer((host, candidate), handler_cls)
        except OSError:
            continue
    # Fallback: let the OS choose any free ephemeral port
    return ReusableThreadingHTTPServer((host, 0), handler_cls)


def cmd_serve(args: argparse.Namespace) -> int:
    directory = Path(args.dir).resolve()
    if not directory.is_dir():
        print(f"Error: directory does not exist: {directory}", file=sys.stderr)
        return 1

    # If a server is already running for this directory, report it and exit cleanly
    existing = read_meta(directory)
    if existing and is_pid_alive(int(existing.get("pid", 0))):
        print(f"BLUEPRINT_URL={existing['url']}", flush=True)
        print(
            f"Server already running (pid={existing['pid']}) at {existing['url']}",
            file=sys.stderr,
            flush=True,
        )
        return 0

    handler_cls = functools.partial(NoCacheHandler, directory=str(directory))
    NoCacheHandler.verbose_logs = args.verbose

    server = bind_server(args.host, args.port, handler_cls)
    actual_host, actual_port = server.server_address[:2]
    url = f"http://{actual_host}:{actual_port}"
    pid = os.getpid()

    meta = {
        "pid": pid,
        "host": actual_host,
        "port": actual_port,
        "url": url,
        "dir": str(directory),
        "started_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    meta_path_for(directory).write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    def handle_shutdown(signum: int, _frame: object) -> None:
        raise KeyboardInterrupt()

    signal.signal(signal.SIGTERM, handle_shutdown)
    signal.signal(signal.SIGINT, handle_shutdown)

    print(f"BLUEPRINT_URL={url}", flush=True)
    print(f"Serving {directory} at {url} (pid={pid})", flush=True)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        cleanup_meta(directory, expected_pid=pid)

    return 0


def cmd_status(args: argparse.Namespace) -> int:
    directory = Path(args.dir).resolve()
    meta = read_meta(directory)
    if not meta:
        print(json.dumps({"running": False, "dir": str(directory)}))
        return 1

    pid = int(meta.get("pid", 0))
    if is_pid_alive(pid):
        print(json.dumps({"running": True, **meta}))
        return 0

    cleanup_meta(directory)
    print(json.dumps({"running": False, "dir": str(directory), "stale_cleaned": True}))
    return 1


def cmd_stop(args: argparse.Namespace) -> int:
    directory = Path(args.dir).resolve()
    meta = read_meta(directory)
    if not meta:
        print("No running blueprint server found.")
        return 0

    pid = int(meta.get("pid", 0))
    if not is_pid_alive(pid):
        cleanup_meta(directory)
        print("Cleaned up stale server metadata.")
        return 0

    try:
        os.kill(pid, signal.SIGTERM)
    except ProcessLookupError:
        cleanup_meta(directory)
        return 0

    for _ in range(30):
        if not is_pid_alive(pid):
            break
        time.sleep(0.1)

    if is_pid_alive(pid):
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

    cleanup_meta(directory)
    print(f"Stopped blueprint server (pid={pid}, url={meta.get('url', '')}).")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Local static preview server for kickoff project blueprints."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_serve = sub.add_parser("serve", help="Find a free port and serve the blueprint directory.")
    p_serve.add_argument("--dir", required=True, help="Blueprint directory to serve.")
    p_serve.add_argument("--host", default="127.0.0.1", help="Host interface (default: 127.0.0.1).")
    p_serve.add_argument("--port", type=int, default=4173, help="Preferred starting port (default: 4173).")
    p_serve.add_argument("--verbose", action="store_true", help="Print HTTP access logs.")
    p_serve.set_defaults(func=cmd_serve)

    p_status = sub.add_parser("status", help="Check whether a blueprint server is running.")
    p_status.add_argument("--dir", required=True, help="Blueprint directory.")
    p_status.set_defaults(func=cmd_status)

    p_stop = sub.add_parser("stop", help="Stop the running blueprint server.")
    p_stop.add_argument("--dir", required=True, help="Blueprint directory.")
    p_stop.set_defaults(func=cmd_stop)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
