#!/usr/bin/env bash
# =============================================================================
# PayBridge — Local repo initialization
# Run this once after cloning, or any time you want to reset the local
# working copy to a clean state. Safe to re-run.
# =============================================================================
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

bold() { printf "\033[1m%s\033[0m\n" "$*"; }
green() { printf "\033[32m%s\033[0m\n" "$*"; }
yellow() { printf "\033[33m%s\033[0m\n" "$*"; }
red() { printf "\033[31m%s\033[0m\n" "$*"; }

bold "==> PayBridge init"

# 1) git init (idempotent)
if [ ! -d .git ]; then
  git init -b main
  green "Initialized git repository on branch 'main'"
else
  yellow "Git already initialized"
fi

# 2) Ensure correct git identity
if [ -z "$(git config user.name)" ]; then
  git config user.name  "Your Name"
  git config user.email "you@users.noreply.github.com"
  yellow "Set placeholder git identity. Update with:"
  echo "    git config user.name  \"Your Real Name\""
  echo "    git config user.email \"<id>+<user>@users.noreply.github.com\""
fi

# 3) Install pre-commit
if command -v pre-commit >/dev/null 2>&1; then
  pre-commit install
  green "pre-commit hooks installed"
else
  yellow "pre-commit not on PATH yet. After pip install, run: pre-commit install"
fi

# 4) Copy .env.example to .env if missing
if [ ! -f .env ]; then
  cp .env.example .env
  yellow "Created .env from .env.example — fill in real secrets"
fi

# 5) Detect first commit
if git rev-parse --verify HEAD >/dev/null 2>&1; then
  yellow "Repo already has commits. Skipping initial scaffold."
else
  # Stage everything except .env
  git add -A
  git add -f .gitignore
  # Ensure .env is not staged
  git reset .env 2>/dev/null || true

  git commit -m "chore: scaffold PayBridge project

Multi-tenant payment API learning project.
See .git-blame-ignore-revs to skip this commit in git blame."

  # Capture the scaffold commit SHA and add to ignore-revs
  SHA="$(git rev-parse HEAD)"
  if ! grep -q "$SHA" .git-blame-ignore-revs; then
    printf "%s scaffold: bulk initial commit\n" "$SHA" >> .git-blame-ignore-revs
    git add .git-blame-ignore-revs
    git commit -m "chore: register scaffold commit in .git-blame-ignore-revs"
  fi
  green "Scaffold commit created and registered in .git-blame-ignore-revs"
fi

# 6) Create the first week branch
if git show-ref --verify --quiet "refs/heads/week-1-foundation"; then
  yellow "Branch week-1-foundation already exists"
else
  git checkout -b week-1-foundation
  green "Created and checked out branch: week-1-foundation"
fi

bold "==> Done. Next steps:"
echo "  1. Edit .env with real values"
echo "  2. docker compose up --build"
echo "  3. docker compose exec web python manage.py migrate"
echo "  4. Open your first issue: gh issue create --template week-assignment.md"
echo "  5. Read docs/COMMIT_STRATEGY.md for the exact commit plan"
echo "  6. Start Week 1, Assignment 1 in docs/COMMIT_STRATEGY.md"
