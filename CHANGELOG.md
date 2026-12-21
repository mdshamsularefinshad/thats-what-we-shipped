# Changelog

## Unreleased

First public version. Tested with Claude Code 2.1.314 on macOS with Python 3.14.

- Seven agents named after *The Office* (US): Erin explores, Oscar researches, Jim plans the technical approach, Pam designs the interface, Darryl implements, Creed tests, Dwight reviews. Michael is the main session.
- Five commands: `/factory`, `/quickfix`, `/research`, `/onboard`, `/newproject`.
- Four hard stops per feature; commit, push, migrations and deploys always need their own approval.
- Guards: secret-file denies, consequential-command asks across thirty tools, per-agent edit scope and shell allowlists for twelve ecosystems, a shell policy that looks through wrappers. Guards fail closed, including when the guard itself cannot run.
- Installer: global or local target, interactive dialogue, per-target manifest, exact uninstall that keeps post-install edits; the user's `CLAUDE.md`, model and plugins are never replaced.
- Jim plans on Fable by default (was Opus with Fable on request); Michael stays on Opus.
- Michael continues the same Darryl, Pam and Creed for follow-up work on a feature (scope extensions, fixes, design changes, test re-runs); Dwight always starts fresh.
- `/factory` stops instead of overwriting another unfinished plan's `active-scope.json`; the README explains running two features at once with git worktrees.
- Onboarding reviews existing hooks and rules, proposes missing tooling with install commands, and records how the repo keeps its documentation.
