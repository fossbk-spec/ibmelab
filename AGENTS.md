# Agent Guidance — public repository

This repository is a controlled publication target. It contains only content
approved for public release from the private lab repository.

- Never copy private source files, records, or notes into this repository.
  A branch or pull request here is already public.
- Never edit `index.html`, `style.css`, or `public-records.json` by hand to
  change lab content. Content changes start in the private repository, pass
  its publication gate, and arrive here as a release package with
  `release-hashes.json`.
- The only files allowed here are the site files, `README.md`, `AGENTS.md`,
  `CLAUDE.md`, `.nojekyll`, `release-hashes.json`, and the validation
  scaffolding in `.github/`, `scripts/`, `tests/`.
  `scripts/validate_public.py` enforces this; run it before every PR.
- Deployment is manual, through the `github-pages` environment with required
  reviewers. Never enable deployment from a branch push, and never restore
  a Pages source that serves `main` directly.
- Never publish or merge automatically.
