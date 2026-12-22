# Changelog

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0]

- Durable LangGraph agent (with a Temporal layer) that resumes from the exact node after a process kill or a long human pause.
- CI on Python 3.11 and 3.12 with ruff; recorded test run and a real multi-process pause/resume transcript in `docs/proof/`.
- Checkpoints are written synchronously (`durability="sync"`) so a hard kill cannot lose the last finished step. Found by CI: LangGraph 0.6+ defaults to async checkpoint writes.
- 5 tests in CI. Dependabot, CodeQL, security policy, contributing guide, templates and pre-commit added.
