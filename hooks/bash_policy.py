#!/usr/bin/env python3
"""Global PreToolUse policy for every Bash call, in every session and sub-agent.

Why it exists
  Permission rules match the command text Claude Code evaluates. A wrapper
  such as RTK rewrites `cat .env` into `rtk read .env` and `git commit` into
  `rtk git commit` before that evaluation, so `Read(.env*)` deny rules and
  `Bash(git commit *)` ask rules no longer match. This hook looks through the
  wrapper and applies the same policy to the real command.

What it does
  deny : any command that names a secret file or folder (.env*, key files,
         cloud credentials, ~/.ssh, ...), templates (*.example, *.sample,
         *.template) excepted.
  ask  : consequential commands → the user is prompted even in auto mode; in
         a headless run they are denied. Built in:
           - git commit/push/merge/rebase/reset/tag, gh pr create/merge, gh release
           - database migrations and seeds: alembic, Laravel artisan, Django
             manage.py, Rails/rake, Prisma, Knex, Sequelize, TypeORM, Flyway,
             Liquibase, dotnet ef, Diesel, sqlx, goose
           - containers and infrastructure: docker push / compose up, kubectl
             apply/delete, helm install/upgrade/uninstall, terraform
             apply/destroy, pulumi up/destroy, cdk, sam, serverless
           - deploys: gcloud deploy, vercel, fly, netlify, eb; ssh/scp/rsync,
             ansible-playbook
         Projects add their own with `askCommands` in .claude/factory.json: a
         list of command prefixes, matched after wrappers are removed.
  else : no opinion (exit 0, nothing printed).

Wired in the settings file by install.py (settings.fragment.json).
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys

SECRET_BASENAMES = re.compile(
    r"^(\.env(\..+)?|.*\.(pem|p12|pfx|jks|keystore)|id_(rsa|ed25519|ecdsa).*"
    r"|.*service[-_]account.*\.json|.*credentials.*\.json|\.npmrc|\.pypirc|\.netrc)$",
    re.I,
)
TEMPLATE_SUFFIX = re.compile(r"\.(example|sample|template)$", re.I)
SECRET_DIRS = ("/.ssh/", "/.aws/", "/.config/gcloud/", "/.kube/", "/secrets/")
SECRET_FILES = ("/.docker/config.json",)

ARTISAN = {"migrate", "migrate:fresh", "migrate:refresh", "migrate:reset", "migrate:rollback", "db:seed", "db:wipe"}
DJANGO = {"migrate", "flush", "loaddata", "sqlflush"}
RAILS = {"db:migrate", "db:rollback", "db:drop", "db:reset", "db:seed", "db:setup", "db:create",
         "db:schema:load", "db:structure:load", "db:migrate:reset", "db:migrate:redo"}
SEQUELIZE = {"db:migrate", "db:migrate:undo", "db:migrate:undo:all", "db:seed", "db:seed:all", "db:drop", "db:create"}

# (command prefix, subcommands that need a prompt). The first word is matched by basename,
# so ./artisan, bin/rails and .venv/bin/alembic all count.
CONSEQUENTIAL = [
    (("git",), {"commit", "push", "merge", "rebase", "reset", "tag"}),
    (("gh", "pr"), {"create", "merge"}),
    (("gh",), {"release"}),
    # database migrations and seeds
    (("alembic",), {"upgrade", "downgrade", "stamp"}),
    (("artisan",), ARTISAN),
    (("php", "artisan"), ARTISAN),
    (("sail", "artisan"), ARTISAN),
    (("manage.py",), DJANGO),
    (("rails",), RAILS),
    (("rake",), RAILS),
    (("prisma", "migrate"), {"deploy", "reset", "dev"}),
    (("prisma", "db"), {"push", "seed", "execute"}),
    (("knex",), {"migrate:latest", "migrate:rollback", "migrate:up", "migrate:down", "seed:run"}),
    (("sequelize",), SEQUELIZE),
    (("sequelize-cli",), SEQUELIZE),
    (("typeorm",), {"migration:run", "migration:revert", "schema:drop", "schema:sync"}),
    (("flyway",), {"migrate", "clean", "undo", "repair"}),
    (("liquibase",), {"update", "rollback", "drop-all", "dropAll"}),
    (("dotnet", "ef", "database"), {"update", "drop"}),
    (("diesel", "migration"), {"run", "revert", "redo"}),
    (("diesel", "database"), {"reset", "setup"}),
    (("sqlx", "migrate"), {"run", "revert"}),
    (("sqlx", "database"), {"drop", "reset"}),
    (("goose",), {"up", "down", "reset", "redo"}),
    # containers and infrastructure
    (("docker",), {"push"}),
    (("docker", "compose"), {"up"}),
    (("docker-compose",), {"up"}),
    (("kubectl",), {"apply", "delete"}),
    (("helm",), {"install", "upgrade", "uninstall", "delete", "rollback"}),
    (("terraform",), {"apply", "destroy"}),
    (("pulumi",), {"up", "destroy"}),
    (("cdk",), {"deploy", "destroy"}),
    (("sam",), {"deploy", "delete"}),
    (("serverless",), {"deploy", "remove"}),
    (("sls",), {"deploy", "remove"}),
    # deploys
    (("vercel",), {"deploy", "--prod", "--production"}),
    (("fly",), {"deploy"}),
    (("flyctl",), {"deploy"}),
    (("netlify",), {"deploy"}),
    (("eb",), {"deploy"}),
]
ALWAYS_ASK = {"ssh", "scp", "rsync", "ansible-playbook"}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish"}
PREFIX_WORDS = {"env", "nice", "time", "command", "nohup", "sudo", "doas", "builtin", "exec"}  # `nice git push` → `git push`
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}
SECRET_STEMS = (".env", "id_rsa", "id_ed25519", "id_ecdsa", ".npmrc", ".pypirc", ".netrc")
SECRET_SUFFIXES = (".pem", ".p12", ".pfx", ".jks", ".keystore")
# `npx prisma ...`, `bundle exec rails ...`, `poetry run alembic ...` → judge the tool they start
RUNNER_WRAPPERS = {"npx", "pnpx", "bunx", "pnpm", "yarn", "bun", "bundle", "poetry", "uv", "pipenv", "pdm"}
RUNNER_FLAGS = {"--yes", "-y", "--no", "--no-install", "exec", "dlx", "x", "run"}
# RTK subcommands that run the rest of the line as a command (`rtk run` goes through sh -c, handled apart)
RTK_RUNS_COMMAND = {"proxy", "bypass", "err", "test", "summary"}


# Split a command into shell words, keeping && || | ; as separate tokens.
def tokens_of(command: str) -> list[str]:
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        return list(lexer)
    except ValueError:
        return command.split()


# Cut the word list at && || | ; so each small command is judged on its own.
def segments(command: str) -> list[list[str]]:
    out: list[list[str]] = [[]]
    for tok in tokens_of(command.replace("\n", " ; ")):
        if tok in ("&&", "||", "|", ";"):
            out.append([])
        else:
            out[-1].append(tok)
    return [s for s in out if s]


# rtk [flags] <cmd> / rtk proxy|bypass|err|test|summary <cmd> → <cmd>; rtk read <file> → cat <file>;
# rtk run <cmd> → sh -c '<cmd>'; npx <tool> → <tool>; nice/time/env/sudo <cmd> → <cmd>. Repeated until
# nothing changes, so nested wrappers (`rtk proxy rtk bypass git push`, `rtk err env X=1 git push`) open up too.
def unwrap(seg: list[str]) -> list[str]:
    while True:
        before = seg
        while seg and (os.path.basename(seg[0]) in PREFIX_WORDS or re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", seg[0])):
            word = os.path.basename(seg[0])
            seg = seg[1:]
            if word == "nice" and seg[:1] == ["-n"]:
                seg = seg[2:]
            while seg and seg[0].startswith("-") and word in ("env", "nice", "sudo", "doas", "nohup", "time"):
                seg = seg[1:]  # flags of the prefix word itself
        if seg and os.path.basename(seg[0]) == "rtk":
            seg = seg[1:]
            while seg and seg[0].startswith("-"):
                seg = seg[1:]  # RTK's global flags: -v, --ultra-compact, --skip-env
            if seg[:1] == ["read"]:
                seg = ["cat"] + seg[1:]
            elif seg[:1] == ["run"]:
                words: list[str] = []
                for tok in seg[1:]:
                    if words or not tok.startswith("-"):
                        words.append(tok)
                    elif tok.startswith("--command="):
                        words.append(tok[len("--command="):])
                    elif tok.startswith("-c") and len(tok) > 2:
                        words.append(tok[2:])  # -c'<cmd>' written as one word
                    # any other leading word is a flag of `rtk run` itself, including -c / --command
                seg = ["sh", "-c", " ".join(words)]
            elif seg[:1] and seg[0] in RTK_RUNS_COMMAND:
                seg = seg[1:]
                while seg and seg[0].startswith("-"):
                    seg = seg[1:]  # the subcommand's own flags
                if seg and re.search(r"[\s;&|<>`$()]", seg[0]):
                    seg = ["sh", "-c", " ".join(seg)]  # one quoted word holds a whole command: RTK runs it in a shell
        if seg and os.path.basename(seg[0]) in RUNNER_WRAPPERS:
            rest = seg[1:]
            while rest and rest[0] in RUNNER_FLAGS:
                rest = rest[1:]
            target = os.path.basename(rest[0]) if rest else ""
            if target in {p[0] for p, _subs in CONSEQUENTIAL} or re.fullmatch(r"python(3(\.\d+)?)?", target):
                seg = rest
        if seg == before:
            return seg


# `sh -c '<cmd>'` and `eval '<cmd>'` carry a whole command inside one word: open it up.
def expand(seg: list[str]) -> list[list[str]]:
    seg = unwrap(seg)
    if not seg:
        return []
    name = os.path.basename(seg[0])
    inner = None
    if name in SHELLS and "-c" in seg[1:]:
        at = seg.index("-c")
        inner = seg[at + 1] if len(seg) > at + 1 else ""
    elif name == "eval":
        inner = " ".join(seg[1:])
    if inner is None:
        return [seg]
    out: list[list[str]] = []
    for sub in segments(inner):
        out.extend(expand(sub))
    return out


# True when a word is a secret file or folder (templates *.example etc. excepted).
def names_secret(token: str) -> bool:
    path = os.path.expanduser(token.strip("'\""))
    if not path or path.startswith("-"):
        return False
    base = os.path.basename(path.rstrip("/"))
    if TEMPLATE_SUFFIX.search(base):
        return False
    if "*" in base or "?" in base:  # a glob that would pick up a secret file counts as naming it
        literal = re.split(r"[*?]", base, 1)[0]
        if len(literal) >= 2 and any(stem.startswith(literal) for stem in SECRET_STEMS):
            return True
        return base.endswith(SECRET_SUFFIXES)
    if SECRET_BASENAMES.match(base):
        return True
    full = os.path.abspath(path) if path.startswith(("/", "~", ".")) else "/" + path
    return any(d in full + "/" for d in SECRET_DIRS) or any(full.endswith(f) for f in SECRET_FILES)


# True when the command is on the built-in list of commands that need a prompt.
def is_consequential(seg: list[str]) -> bool:
    if not seg:
        return False
    name = os.path.basename(seg[0])
    if name in ALWAYS_ASK:
        return True
    if name == "vercel" and len(seg) == 1:
        return True  # bare `vercel` deploys
    if re.fullmatch(r"python(3(\.\d+)?)?", name) and len(seg) > 1 and os.path.basename(seg[1]) == "manage.py":
        return len(seg) > 2 and seg[2] in DJANGO
    if name == "git":  # skip global options: git -C dir -c k=v commit → git commit
        rest = seg[1:]
        while rest and rest[0].startswith("-"):
            rest = rest[2:] if rest[0] in GIT_OPTIONS_WITH_VALUE else rest[1:]
        seg = ["git"] + rest
    for prefix, subs in CONSEQUENTIAL:
        if name == prefix[0] and seg[1:len(prefix)] == list(prefix[1:]):
            rest = seg[len(prefix):]
            if rest and rest[0] in subs:
                return True
    if name == "gcloud" and "deploy" in seg[1:]:
        return True
    return False


# Command prefixes the project itself marked as consequential (.claude/factory.json → askCommands).
def project_ask_prefixes(payload: dict) -> list[str]:
    project = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or os.getcwd()
    try:
        with open(os.path.join(project, ".claude", "factory.json"), encoding="utf-8") as fh:
            cfg = json.load(fh)
    except (OSError, ValueError):
        return []
    items = cfg.get("askCommands", []) if isinstance(cfg, dict) else []
    return [" ".join(c.split()) for c in items if isinstance(c, str) and c.strip()]


# True when the command starts with one of the project's askCommands entries.
def matches_project(seg: list[str], prefixes: list[str]) -> bool:
    joined = " ".join(seg)
    return any(joined == p or joined.startswith(p + " ") for p in prefixes)


# Print the "ask" decision for Claude Code and stop.
def ask(seg: list[str], why: str) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"{why}: {' '.join(seg[:3])}",
        }
    }))
    sys.exit(0)


# Entry point: deny secrets, ask for consequential commands, otherwise stay silent.
def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        sys.exit(0)
    if payload.get("tool_name") != "Bash":
        sys.exit(0)
    command = payload.get("tool_input", {}).get("command")
    if not isinstance(command, str) or not command.strip():
        sys.exit(0)

    project_prefixes = project_ask_prefixes(payload)
    for seg in [s for raw in segments(command) for s in expand(raw)]:
        for tok in seg:
            if names_secret(tok):
                sys.stderr.write(f"bash_policy: blocked, `{tok}` is a secret file or folder (templates *.example/*.sample/*.template are allowed)\n")
                sys.exit(2)
        if is_consequential(seg):
            ask(seg, "consequential command needs explicit approval")
        if matches_project(seg, project_prefixes):
            ask(seg, "listed in .claude/factory.json askCommands, needs explicit approval")
    sys.exit(0)


if __name__ == "__main__":
    main()
