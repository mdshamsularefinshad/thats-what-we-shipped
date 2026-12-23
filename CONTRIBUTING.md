# Contributing

Issues and pull requests are welcome. Keep changes small and focused; one guard fix or one skill improvement per pull request.

## Before you open a pull request

```bash
python3 -m unittest discover -s tests -q     # must print OK
```

- A change to a guard (`hooks/*.py`, `project/hooks/*.py`) needs a test in `tests/`: one case that is now allowed or blocked, in the style of the existing lists.
- A change to an agent or skill is prose; try it once on a throwaway repo (`python3 install.py --local <demo repo>`, open it, accept the trust dialog, run the agent or command) and say in the pull request what you saw.
- A change to `install.py` needs a case in `tests/test_install.py`; the tests run against temporary folders, never against your real `~/.claude`.
- A change to the faces mod (`skills/factory-faces/`) needs `claude plugin test skills/factory-faces` to pass.
- Keep the README's tables in step: agent names, tools and models in `agents/` must match "What you get" and "Model policy".

## Ground rules that do not change

- Everything unknown stays blocked. A new tool is allowed by adding it to the allowlist in its read-only form, never by loosening a check.
- The installer writes only under `~/.claude` or the target repository, and uninstall must remove exactly what install created.
- Nothing in this repository names a particular project, path or person; project facts belong in each project's own `factory.json` and `CLAUDE.md`.

## Reporting a problem

Say which Claude Code version (`claude --version`), which Python (`python3 --version`), the operating system, and whether the install was global or local. For a guard problem, include the exact command and the guard's message.
