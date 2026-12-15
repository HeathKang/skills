# Personal Agent Skills

A personal repository of reusable Agent Skills following the standard `SKILL.md` directory layout, compatible with **Antigravity**, **Codex**, **Claude Code**, and other tools supporting the Agent Skills format.

## Directory Structure

```text
.
├── README.md
├── scripts/
│   └── install.sh                 # Symlink skills into global tool directories
└── skills/
    └── <skill-name>/
        ├── SKILL.md               # Main skill instructions (YAML frontmatter + workflow)
        ├── scripts/               # Executable helper scripts
        ├── resources/             # Templates and static assets
        └── references/            # On-demand detailed reference docs
```

## Available Skills

| Skill | Description |
| :--- | :--- |
| [`kickoff`](./skills/kickoff/SKILL.md) | Interactive project blueprint host: automatically finds a free local port and serves a zero-build blueprint website covering project vision/MVP, clickable UI design prototypes, tech stack trade-offs, Mermaid system architecture diagrams, and roadmap — with built-in in-page annotations and one-click Markdown feedback export. |
| [`retro`](./skills/retro/SKILL.md) | Lightweight iteration retrospective: verifies proof of work, distills pitfalls and validated patterns, and routes minimal add/supersede/prune updates into persistent project files (`AGENTS.md`, `WORKFLOW.md`, or decision logs) without bloating global rules or adding inline code comments. |
| [`sync-gdrive-r2`](./skills/sync-gdrive-r2/SKILL.md) | Previews and verifies rclone backups, restores and public media mirrors, with Pets-specific filters and staging checks. |
| [`gflow-safe`](./skills/gflow-safe/SKILL.md) | Serializes Google Flow CLI calls with pacing, a rolling limit and persistent cooldowns. |
| [`music-dl`](./skills/music-dl/SKILL.md) | Searches NetEase or Jamendo with musicdl and exports a selected track to a verified MP3. |

## Installation & Sync

Use `scripts/install.sh` to symlink skills from this repository into your global agent directories (symlinks ensure local edits take effect immediately):

```bash
# Install all skills to Antigravity (default: ~/.gemini/config/skills/)
./scripts/install.sh

# Install all skills to Codex (~/.codex/skills/)
./scripts/install.sh --target codex

# Install all skills to Antigravity, Codex, and Claude Code
./scripts/install.sh --target all

# Install a specific skill
./scripts/install.sh --target antigravity kickoff
./scripts/install.sh --target codex kickoff

# Check installation status
./scripts/install.sh --status --target all

# Uninstall symlinks
./scripts/install.sh --uninstall --target codex kickoff
```

### Target Directories

| `--target` | Destination Directory |
| :--- | :--- |
| `antigravity` (default) | `~/.gemini/config/skills/` |
| `codex` | `~/.codex/skills/` |
| `claude` | `~/.claude/skills/` |
| `all` | All of the above |

## Credential safety

Use local client authentication and keep secrets outside the repository. The
[authoring rules](AGENTS.md#credential-safety) apply to all skills. Use only
empty values in `.env.example`. Keep credential files, logs and signed links
out of examples, screenshots and published media.

The optional local Git hook runs a Python standard-library scanner on the entire
index before each commit. On a fresh clone, inspect existing hooks first.
If a hook directory is already in use, add the scanner to that workflow.

```bash
git config --local core.hooksPath .githooks
python3 scripts/check_secrets.py --worktree
python3 scripts/check_secrets.py
python3 tests/test_security.py
```

The working tree check includes tracked and non-ignored untracked files. The
index check reads staged blobs even if the working copy has since changed.
Findings identify paths, rules and line numbers without printing matched lines.
Review findings locally, replace secrets with runtime lookups and restage.
The scanner checks common credential patterns and private filenames. It can
miss custom formats, encoded values, archives and secrets in history. Local
hooks do not enforce checks on other clones or remote pushes.
