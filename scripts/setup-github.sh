#!/usr/bin/env bash
# =============================================================================
# PayBridge — One-shot GitHub setup
# After running this you'll have: a public repo, 5 milestones, ~15 labels,
# and a project board. Requires `gh auth login` first.
# =============================================================================
set -euo pipefail

REPO="${1:-paybridge}"
VISIBILITY="${2:-public}"

bold() { printf "\033[1m%s\033[0m\n" "$*"; }
green() { printf "\033[32m%s\033[0m\n" "$*"; }

if ! command -v gh >/dev/null 2>&1; then
  echo "gh CLI not found. Install: https://cli.github.com/" >&2
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "Run: gh auth login" >&2
  exit 1
fi

bold "==> Creating GitHub repo: $REPO ($VISIBILITY)"
gh repo create "$REPO" --"$VISIBILITY" --source=. --remote=origin --push || \
  echo "Repo may already exist — continuing"

bold "==> Creating labels"
if [ -f .github/labels.json ]; then
  # labels.json uses the API schema, iterate manually
  gh label list --limit 200 --json name --jq '.[].name' > /tmp/existing_labels.txt
  python - <<'PY' || true
import json, subprocess, sys
with open('.github/labels.json') as f:
    data = json.load(f)
existing = set(open('/tmp/existing_labels.txt').read().split())
for lbl in data['labels']:
    if lbl['name'] in existing:
        continue
    subprocess.check_call([
        'gh', 'label', 'create', lbl['name'],
        '--color', lbl['color'].lstrip('#'),
        '--description', lbl.get('description', ''),
    ])
PY
  green "Labels synced"
fi

bold "==> Creating milestones"
for i in 1 2 3 4 5; do
  case $i in
    1) TITLE="Week 1: Foundation & Tooling" ;;
    2) TITLE="Week 2: Auth, Multi-tenancy & API Keys" ;;
    3) TITLE="Week 3: Payments & Idempotency" ;;
    4) TITLE="Week 4: Ledger, Webhooks & Dashboard" ;;
    5) TITLE="Week 5: QA Suite, Security & Deploy" ;;
  esac
  gh milestone create --title "$TITLE" 2>/dev/null || \
    echo "  milestone $i exists or skipped"
done
green "Milestones ready"

bold "==> Creating project board"
gh project create --title "PayBridge Sprint Board" --format board 2>/dev/null || \
  echo "  project exists or skipped"

bold "==> Enabling branch protection on main"
gh api -X PATCH repos/:owner/$REPO/branches/main/protection \
  -H "Accept: application/vnd.github+json" \
  --input - <<'JSON' 2>/dev/null || echo "  (needs admin rights — set this manually if it failed)"
{
  "required_status_checks": {
    "strict": true,
    "contexts": ["lint", "test"]
  },
  "enforce_admins": false,
  "required_pull_request_reviews": null,
  "restrictions": null
}
JSON

bold "==> Done. Suggested next command:"
echo "  gh issue create --template week-assignment.md --title 'Week 1: Foundation setup'"
