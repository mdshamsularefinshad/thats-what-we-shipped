---
name: onboard
description: Onboard an existing repository into the "That's What We Shipped" workflow — inspect architecture, conventions, tooling, tests and constraints; review existing hooks and rules and suggest missing ones; name missing linters, formatters, type checkers and test runners with install commands; then propose CLAUDE.md, .claude/settings.json, .claude/factory.json and docs/planning for approval. Every item is the user's choice. Nothing is written without approval; nothing is installed.
argument-hint: "[optional focus, e.g. 'backend only']"
disable-model-invocation: true
---

# /onboard — bring an existing repo into the factory

Focus: $ARGUMENTS

You are Michael. This is a read-then-propose task. Every file you propose is shown in full and written only after the user approves it. Writes under `.claude/` prompt the user anyway (global ask rule). You never install anything: a tool the user wants is installed by the user, with the exact command you give.

## 0. Empty folder?

If the folder has no source files (only a `.git`, a README, or nothing), stop: this is a greenfield project. Say so and point to `/newproject <one-line idea>`, which asks the discovery questions first. Do not inspect an empty folder.

## 1. Ask two things first

1. Is this a **personal prototype** or **intended for production with real users**? (Decides how strict tests, review and secrets handling should be.)
2. Anything you must not touch or must know (branches, deadlines, teammates, deployment)?

## 2. Inspect (no edits)

Use **Erin** (`erin-explorer`) for a broad sweep when the repo is large; read yourself when it is small. Establish, with file evidence:
- languages, frameworks, package managers, how to run, build, test, lint, type-check (exact commands, from package.json / pyproject / composer.json / Gemfile / *.csproj / Cargo.toml / go.mod / Makefile / CI config)
- architecture: entry points, layers, where logic lives, data stores, migrations, external services
- conventions: naming, error handling, logging, formatting tools, import style
- tests: runner, layout, how fixtures work, coverage of risky areas; what is missing
- secrets and config: `.env*`, key files, credentials, their templates; anything committed that should not be
- existing agent setup: CLAUDE.md, AGENTS.md, `.claude/` (settings, hooks, rules, skills), docs
- documentation: where the docs live (README, `docs/`, a wiki folder, docstrings, OpenAPI, Storybook), which docs describe which code, and how they are kept current: a `sync-docs` skill, a docs script, a CI job, a CONTRIBUTING rule, or nothing. An existing sync mechanism is the repo's own and is kept as it is; the factory uses it rather than replacing it.
- deployment: Dockerfiles, compose, CI, deploy scripts, infra

Report findings in plain language with paths. Flag risks (no tests, secrets in repo, no lint) without fixing anything.

## 3. Hooks: review what exists, suggest what is missing

Inventory `.claude/hooks/` and the hook wiring in `.claude/settings.json`. For each existing hook, one line: event, what it does, whether the tool it calls exists in the repo, whether its paths still match the layout. Give a verdict: **keep**, **fix** (stale path, deprecated flag, wrong event), or **retire** (what it checks no longer exists).

Then suggest hooks the repo would benefit from and does not have, each with one line of reason. Usual candidates, only where the tool exists or the user installs it in step 5:
- lint on edit (kit `lint_changed_file.py`, one `lintOnEdit` entry per area)
- type-check on edit (the same hook; an entry whose command is the type checker, with or without `{file}`)
- forbidden patterns (kit `forbidden_patterns.py`): debug output, raw SQL, `console.log`, whatever the repo's rules forbid
- a project-specific guard that the global deny rules do not cover

Ask per item: keep / fix / retire / create / skip. Create from the kit when it fits (`python3 <factory-repo>/install.py --kit <this repo>` copies the scripts; `factory.json` drives them); otherwise show the script in full. Write only what is approved.

## 4. Rules: the same four moves

Inventory `.claude/rules/*.md` with their `paths:`. Check that each path pattern still matches real files and that the rule's claims still match the code. Verdict per rule: keep / fix / retire.

Suggest a rule only for an area where an agent would otherwise get something wrong: a convention that lives in `CLAUDE.md` prose but applies to one folder, a layout or API-format rule, a migrations rule. Template: `project/rules/_TEMPLATE.md`. Ask per item: keep / fix / retire / create / skip.

## 5. Tooling: what exists, what is missing, the user's call

For each area of the repo (backend, frontend, mobile, infra): is there a **linter**, a **formatter**, a **type checker**, a **test runner**? Confirm what exists with the file that proves it. For each missing one, propose the standard tool for that stack from `${CLAUDE_SKILL_DIR}/templates/tooling.md`: the install command, the config it needs, and the hook or check that pairs with it. Ask per tool: **install now** (the user runs the command; you then propose the matching hook and `approvedChecks` entry) / **later** (note it in the finish summary) / **no**.

Rules: never run the install yourself; never add a hook for a tool that is not installed; a tool the user declines is not mentioned again in this run.

## 6. Propose the files, show, wait

Prepare from `${CLAUDE_SKILL_DIR}/templates/`. The templates are placeholders, not defaults: every `<placeholder>` is replaced with a value taken from this repo's files in step 2, keys this repo does not need are removed, and no placeholder may survive into a written file. The folder names, commands and patterns of another project are never a starting point; the worked example in `templates/tooling.md` shows what a finished file looks like for one particular layout.
- `CLAUDE.md` (or a diff to the existing one): what the project is, commands, architecture map, non-negotiable rules, where detail lives, and a Documentation line: where the docs are and how they are kept current (the repo's own sync command or skill if it has one, otherwise "edit by hand, proposed at the end of each /factory run"). Short; link to docs rather than repeat them.
- `.claude/settings.json`: allow rules for the exact test/lint/type-check commands, deny rules for this project's secret files beyond the global ones, the hook wiring agreed in step 3.
- `.claude/factory.json`: `testPaths` matching this repo's layout, `approvedChecks` for check commands the guards do not know (for example `npm run build`, `php artisan test`, `bundle exec rspec`), `askCommands` for this repo's consequential commands the global policy does not know (its own deploy script, a custom migration runner, anything that touches a live system), and the `lintOnEdit` / `forbiddenPatterns` entries agreed in step 3. The built-in ask list already covers git, the common migration tools and the common deploy tools; list only what is missing.
- `docs/planning/specs/` and `docs/planning/plans/` folders (empty, with a one-line README); `docs/planning/design/` and `docs/planning/research/` are created on first use.
- The rules agreed in step 4.
- The optional, generic project kit: its skills (`brainstorm`, `root-cause`, `tdd`, `verify`) if the user wants them, copied with the same `--kit` command.

## 6b. Make the copied skills project-specific

Each copied skill starts with a `## Project facts` block of `<placeholders>`. Fill every placeholder from what step 2 found, with real paths and commands from this repo, not generic wording:
- `root-cause`: log file and the grep that isolates one request; the tables or files that record requests; single-test and suite commands; what counts as sensitive data here.
- `tdd`: which areas have a runner; test folders and how they mirror the source; single-file and suite commands with the folder to run from; test style; the rules a change most often breaks.
- `brainstorm`: the docs to read first; the request path / layering; final check commands per area; the non-negotiable rules.
- `verify`: launch command and ready line, smoke check, the steps to reach a change, where to look, cleanup.

Show each filled skill as a diff against the copy, write it on approval. Report any placeholder you could not fill, and leave it as `<…>` rather than inventing a value; a skill with unfilled facts says so on its first line, so the user sees it.

Show everything, then ask for approval per file. Write only what is approved. Nothing else changes.

## 7. Finish

Summarize: what exists now (hooks, rules, tooling, files), what was proposed and declined, what was deferred to "later", and the first suggested `/factory` or `/quickfix` task to validate the setup on something small.
