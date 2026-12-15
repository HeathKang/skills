# AGENTS.md

Repository guidelines for agents working on this personal skills repository.

## Purpose

This repository stores reusable Agent Skills following the standard `SKILL.md` format so they can be shared across **Antigravity**, **Codex**, **Claude Code**, and other compatible agent tools.

## Repository Layout

```text
.
├── AGENTS.md                   # Repository-level instructions for agents
├── README.md                   # User-facing documentation and skill catalog
├── scripts/
│   └── install.sh              # Symlink installer for global tool directories
└── skills/
    └── <skill-name>/
        ├── SKILL.md            # Required: YAML frontmatter + concise procedure
        ├── scripts/            # Optional: executable helper scripts
        ├── resources/          # Optional: templates and static assets
        └── references/         # Optional: detailed on-demand docs
```

## Authoring Standards

1. **Naming**: Use lowercase, hyphenated skill directory names (`skills/<skill-name>/`) matching the `name` field in `SKILL.md`.
2. **Frontmatter**: Every `SKILL.md` must begin with YAML frontmatter containing `name` and a third-person `description` that clearly states *what* the skill does and *when* it should trigger.
3. **Progressive Disclosure**: Keep `SKILL.md` focused and concise. Move bulky checklists, schemas, or examples into `references/` and link to them with relative paths.
4. **Zero-Dependency Helpers**: Prefer standard-library scripts (Python 3 stdlib or POSIX/bash) under `scripts/` so skills work out of the box in any target workspace without installing external packages.
5. **Cross-Tool Portability**: Avoid vendor-specific syntax inside `SKILL.md` unless strictly necessary; instructions should work cleanly in Antigravity, Codex, and Claude Code.
6. **Documentation Sync**: Whenever adding, renaming, or removing a skill, update the Available Skills table in `README.md`.
7. **Language**: Keep repository documentation, scripts, and default templates in English (individual skills may localize generated user-facing output to match the user's conversation language).

## Verification & Installation

- Validate shell scripts with `bash -n <script>` and Python scripts with `python3 -m py_compile <script>`.
- Ensure helper scripts have executable permissions (`chmod +x`).
- Sync skills to local agent directories using:
  ```bash
  ./scripts/install.sh --target antigravity
  ./scripts/install.sh --target codex
  ```

## Credential safety

- Keep credentials in the user's configured client, keychain or runtime environment.
  Never embed real values in skills, templates, examples, tests, command arguments,
  filenames, Git metadata or generated artifacts. Use empty fields in sample configs.
- Pass only required credentials to trusted tools. Avoid dumping environments,
  auth files, raw HTTP exchanges, cookies, signed URLs or full exception payloads.
  Redact before forwarding output to logs, other agents, or the user.
- Keep runtime state outside the repository. Use private temporary directories
  for sensitive intermediates. Review publish filters before uploading artifacts.
- Run `python3 scripts/check_secrets.py --worktree` before staging and
  `python3 scripts/check_secrets.py` after staging. Inspect the intended changes
  for formats the scanner may miss. Fix findings without echoing secret values.
- If a credential was exposed, stop sharing it, notify the owner privately with
  the affected location and recommend revocation or rotation. Coordinate any
  history cleanup with the owner.
