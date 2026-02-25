# CLAUDE.md — AI Assistant Guide for remote-claude

This file provides context and conventions for AI assistants (Claude Code and
similar tools) working in this repository.

---

## Repository Overview

- **Repository**: `zakaria-statistics/remote-claude`
- **Purpose**: Remote Claude deployment and infrastructure project.
- **Current State**: Initial setup — no source files have been committed yet.
- **Primary Branch**: `main` (or as designated per task)

---

## Git Workflow

### Branch Naming

AI-assisted branches follow this convention:

```
claude/<short-description>-<SESSION_ID>
```

Examples:
- `claude/add-claude-documentation-P8JPF`
- `claude/fix-auth-bug-XY12Z`

Never push to `main` directly. All changes go through feature branches and
pull requests.

### Making Changes

```bash
# Always develop on the designated feature branch
git checkout -b claude/<description>-<SESSION_ID>

# Stage and commit with clear messages
git add <specific-files>
git commit -m "Short imperative summary of change"

# Push with upstream tracking
git push -u origin claude/<description>-<SESSION_ID>
```

### Commit Messages

- Use the imperative mood: "Add feature" not "Added feature"
- Keep the subject line under 72 characters
- Reference relevant issue numbers when applicable
- Do not include session metadata or AI signatures in commit messages unless
  explicitly instructed

### Push Rules

- Always use `git push -u origin <branch-name>`
- Branch names **must** start with `claude/` and end with the matching session
  ID — pushes to branches that don't match will return HTTP 403
- On network failures, retry up to 4 times with exponential backoff:
  2 s → 4 s → 8 s → 16 s

---

## Development Conventions (to be updated as code is added)

When source code is introduced, this section should be updated to reflect:

- **Language / Runtime**: e.g. Node.js 20, Python 3.12, Go 1.22
- **Package manager**: e.g. npm, pnpm, uv, go modules
- **Code style**: linter and formatter settings
- **Directory layout**: where source, tests, scripts, and config live

---

## Testing

Once a test suite exists, document here:

- How to run all tests: `<command>`
- How to run a single test file
- Required environment variables for tests
- Where fixtures or mocks live

---

## Environment & Configuration

- Never commit secrets, tokens, or credentials to the repository
- Use `.env` files (excluded via `.gitignore`) for local secrets
- Provide a `.env.example` with placeholder values for every variable the
  project requires

---

## For AI Assistants

### Before Making Changes

1. Read the relevant source files with the `Read` tool before editing them.
2. Search for existing implementations with `Grep` / `Glob` before adding new ones.
3. Check open issues / PR descriptions for accepted design decisions.

### What to Avoid

- Do not push to `main` or any branch not designated for the current task.
- Do not delete files or branches without explicit user confirmation.
- Do not introduce dependencies without noting them in the commit message.
- Do not commit `.env` files, build artifacts, or binary blobs.
- Do not use `--no-verify` or skip pre-commit hooks unless the user explicitly
  asks.

### When Stuck

- Prefer asking the user over guessing at intent.
- Do not retry a failing command in a loop — diagnose the root cause first.
- Use the `AskUserQuestion` tool to surface blocking decisions cleanly.

---

## CI/CD

No CI/CD pipeline has been configured yet. When one is added (GitHub Actions,
CircleCI, etc.) document the pipeline stages and required secrets here.

---

## Changelog

| Date       | Author        | Notes                                      |
|------------|---------------|--------------------------------------------|
| 2026-02-25 | Claude (AI)   | Initial CLAUDE.md created for empty repo   |
