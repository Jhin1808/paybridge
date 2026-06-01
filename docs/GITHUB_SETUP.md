# GitHub Setup Guide

> Walk-through for making this repo look like a polished open-source
> project the moment you push it.

## 1. Create the GitHub repo

On GitHub.com → New repository:

- **Name:** `paybridge` (or your own variant)
- **Description:** "A Stripe-style multi-tenant payment API platform — Python, Django, Docker, full QA suite."
- **Visibility:** Public
- **Initialize with:** NONE (we already have a local repo)

Or use the script (preferred):

```bash
gh auth login
bash scripts/setup-github.sh paybridge public
```

This will:

- Create the remote repo
- Push `main`
- Create 15 labels (from `.github/labels.json`)
- Create 5 milestones (one per week)
- Create a project board
- Enable branch protection on `main` (requires `lint` and `test` checks)

## 2. Repo settings to tweak by hand

Visit `https://github.com/<you>/paybridge/settings`:

### General
- ✅ Allow Issues
- ✅ Allow Discussions
- ❌ Allow Wiki (use `docs/` in repo instead)

### Pages (optional, for docs site)
- Source: `main` branch, `/docs` folder
- Theme: Cayman or Architect

### Code security
- ✅ Dependabot security updates
- ✅ Dependabot version updates
- ✅ Secret scanning
- ✅ Push protection (blocks accidental secret commits)

## 3. Pinned repo on your profile

On your profile page → Customize your pins → pin `paybridge` first.

## 4. Topics

In the repo sidebar, click the gear next to "About" and add topics:

```
python django django-rest-framework payments stripe-api
fintech api docker docker-compose github-actions
postgresql redis celery htmx playwright pytest
learning open-source
```

These are searchable on GitHub and show on your profile's "Pinned"
widget.

## 5. Project board workflow

Create columns: `Backlog` · `In Progress` · `In Review` · `Done`.

Open 5 issues (one per week) using the `week-assignment` template.
Move them as you work.

## 6. Releases

After each week:

```bash
git checkout main
git pull
git tag -a v0.3.0 -m "Week 3 — payments & idempotency"
git push --tags
```

Then on GitHub: Releases → Draft a new release → pick the tag →
write a short summary in the description (2-3 sentences) using the
PR's "What I learned" section.

## 7. Insights to check before tagging a release

- **Insights → Commits** — show steady activity, not one mega-commit.
- **Insights → Contributors** — should be 100% you.
- **Insights → Code frequency** — adds > deletes is fine.
- **Pulse** — closed issues vs open.

## 8. Demo

Once Week 4 ships, record a 2-minute Loom:

1. Show the dashboard.
2. Make a `curl` API call to create a payment intent.
3. Show the webhook delivery in Celery logs.
4. Show the ledger double-entry balance.

Embed it in the README.

## 9. Resume + LinkedIn

In your README "About" section, link to:

- The live Fly.io URL
- The Loom demo
- A short blog post on dev.to about the ledger

Pin the repo and the blog post on your GitHub profile.
