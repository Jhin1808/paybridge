# Contributing to PayBridge

This is a personal learning project, but it follows open-source conventions
so the public history reads like a real professional repo.

## How this project is structured

PayBridge is a **5-week learning sprint**. Each week has a small set of
assignments tracked as GitHub issues (label `week-N`). Each assignment
becomes a Pull Request from a branch named `week-N-<slug>` into `main`.

```
main  ←  week-1-foundation  ←  PR "feat: foundation, Docker, CI"
        week-2-auth         ←  PR "feat: JWT + API keys + multi-tenancy"
        week-3-payments     ←  PR "feat: payments + idempotency"
        week-4-async        ←  PR "feat: ledger + webhooks + dashboard"
        week-5-quality      ←  PR "feat: QA suite + deploy"
```

## Workflow for each assignment

1. Open (or pick) the issue for the assignment.
2. Create a branch: `git checkout -b week-2-api-key-hashing`
3. Commit in small, atomic, conventional-commit-style chunks.
4. Push and open a PR. **Fill out the PR template fully** — the
   "What I learned" and "Bugs I hit" sections are the heart of this
   project.
5. Squash-merge once CI is green.
6. Append a reflection to `docs/LEARNING_LOG.md`.
7. Tag the week's release: `git tag -a v0.2.0-week-2 -m "Week 2 done"`.

## Commit message style (Conventional Commits)

```
<type>(<scope>): <short summary>

<body explaining the why>

<footer with issue refs>
```

Types: `feat`, `fix`, `chore`, `docs`, `test`, `refactor`, `perf`, `ci`.

Examples:
- `feat(payments): add PaymentIntent state machine`
- `fix(idempotency): handle concurrent requests with Redis SETNX`
- `test(api-keys): cover revoked-key authentication path`

## Local development

```bash
cp .env.example .env             # then fill in secrets
docker compose up --build        # starts web, db, redis, celery
docker compose exec web bash     # shell into container
pytest                           # run tests
ruff check . && ruff format .    # lint + format
```

## Code review checklist

- [ ] Does it have tests?
- [ ] Does it update `docs/LEARNING_LOG.md`?
- [ ] Does the PR description tell a story (what I learned, bugs I fixed)?
- [ ] Are secrets out of the diff? (gitleaks will catch them)
- [ ] Is the coverage above 85%?

Thanks for taking this learning journey seriously. Future-you (in an
interview) will thank present-you for the receipts.
