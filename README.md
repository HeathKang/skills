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
