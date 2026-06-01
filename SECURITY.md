# Security Policy

## Supported versions

PayBridge is a personal learning project. Security updates are best-effort
and apply to the `main` branch only.

## Reporting a vulnerability

If you discover a security issue in this project (or want to report a
defensive lesson learned), please email the maintainer directly rather
than opening a public issue. This project intentionally contains
intentional "vulnerabilities to fix" assignments — see
`docs/SECURITY.md` for the full list and learning context.

## Security tooling in this repo

- **Bandit** — Python static analysis (`bandit -c .bandit -r src/`)
- **Safety** — Python dependency vulnerability DB
- **pip-audit** — alternative dependency scanner
- **gitleaks** — secret scanner (GitHub Action)
- **Trivy** — container image scanner
- **Dependabot** — automated dependency PRs

## Security lessons covered

See `docs/SECURITY.md` for the OWASP Top 10 mapping to specific code in
this codebase. Every "bug" introduced in an assignment is documented in
the corresponding `docs/LEARNING_LOG.md` entry.
