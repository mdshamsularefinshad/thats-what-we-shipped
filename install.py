#!/usr/bin/env python3
"""Install "That's What We Shipped" globally or into one repository, or remove it.

    python3 install.py                       interactive: install globally, locally, or remove
    python3 install.py --global              install / update into ~/.claude
    python3 install.py --local [REPO]        install / update into REPO/.claude
                                             (REPO defaults to the folder you are in;
                                             a subfolder resolves to the git root)
    python3 install.py --local REPO --private
                                             settings go to .claude/settings.local.json

    Add to any target:  --dry-run   show what would change, touch nothing
                        --check     report drift between repo and target
                        --uninstall remove installed files, restore backups
    An action flag without --global/--local acts on the global target.

    python3 install.py --kit REPO [--force]
        copy the optional per-project kit (project/skills, project/hooks,
        project/rules) into REPO/.claude/. Existing files are kept unless
        --force. Nothing global changes.
    python3 install.py --kit REPO --remove
        delete kit files that are still identical to this repo's copies; a
        file edited since (by /onboard or by hand) is kept and listed.
        Never touches factory.json, settings, CLAUDE.md or docs/planning.

Global target: agents, skills, hooks and output styles go to ~/.claude; the working rules go
to ~/.claude/michael.md, imported by one line appended to ~/.claude/CLAUDE.md
(your own rules stay as they are); the settings fragment is merged into
~/.claude/settings.json.

Local target: the same files go to REPO/.claude; the working rules go to
REPO/.claude/michael.md, imported by one line appended to REPO/CLAUDE.md;
hook paths are rewritten from $HOME/.claude to $CLAUDE_PROJECT_DIR/.claude;
the six ask rules on ~/.claude/* are dropped (Edit(.claude/**) covers them).

Each target records what it owns in a .factory-manifest.json next to its
files, so --check and --uninstall act on exactly that target. settings and
the global CLAUDE.md are backed up once as *.pre-factory and restored on
uninstall; files the installer created are removed again. A settings file or
global CLAUDE.md edited after the install is saved as *.factory-removed
before the backup replaces it, so nothing the user wrote is lost.
"""

from __future__ import annotations

import sys

if sys.version_info < (3, 10):
    sys.exit(f"install.py needs Python 3.10 or newer; this is Python {sys.version.split()[0]}. "
             "See the Install section of the README for how to get one.")

import argparse  # noqa: E402
import copy  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import shutil  # noqa: E402
import stat  # noqa: E402
import subprocess  # noqa: E402
from dataclasses import dataclass  # noqa: E402

REPO = os.path.dirname(os.path.abspath(__file__))
FRAGMENT = os.path.join(REPO, "settings.fragment.json")
COPY_DIRS = ("agents", "skills", "hooks", "output-styles")
USER_CHOICE = ("outputStyle",)  # set only when the user has none; never replaced
IMPORT_LINES = {"global": "@michael.md", "local": "@.claude/michael.md"}  # relative to the importing CLAUDE.md
HOME_PREFIX = "$HOME/.claude"
LOCAL_PREFIX = "$CLAUDE_PROJECT_DIR/.claude"
BACKUP_SUFFIX = ".pre-factory"
FACES_META = os.path.join("skills", "factory-faces", ".claude-plugin")  # Claude Code generates types/ in here


@dataclass
class Target:
    kind: str  # "global" | "local"
    claude_dir: str  # ~/.claude or REPO/.claude
    settings: str  # settings file the fragment is merged into
    rules_file: str  # where CLAUDE.md from this repo lands (michael.md)
    claude_md: str  # the CLAUDE.md that imports rules_file
    manifest: str

    @property
    def import_line(self) -> str:
        return IMPORT_LINES[self.kind]

    def describe(self) -> str:
        return self.claude_dir if self.kind == "global" else os.path.dirname(self.claude_dir)


def global_target(home: str | None = None) -> Target:
    home = home or os.path.expanduser("~/.claude")
    return Target("global", home, os.path.join(home, "settings.json"), os.path.join(home, "michael.md"),
                  os.path.join(home, "CLAUDE.md"), os.path.join(home, ".factory-manifest.json"))


def local_target(repo: str, private: bool = False) -> Target:
    claude_dir = os.path.join(repo, ".claude")
    settings = os.path.join(claude_dir, "settings.local.json" if private else "settings.json")
    return Target("local", claude_dir, settings, os.path.join(claude_dir, "michael.md"), os.path.join(repo, "CLAUDE.md"),
                  os.path.join(claude_dir, ".factory-manifest.json"))


# ---------------------------------------------------------------- repository lookup

def git(root: str, *args: str) -> str | None:
    """stdout of a git command run in `root`, or None when git fails or is missing."""
    try:
        done = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    return done.stdout.strip()


def find_repo(path: str) -> str:
    """Turn what the user typed into the git root to install into.

    Raises ValueError with a one-line, user-facing message when `path` cannot
    be used. Must hold:
      - "~" and relative paths are accepted
      - a subfolder of a repository resolves to that repository's root
      - a path that does not exist, or is not inside a git repository, raises
      - the returned path is absolute with symlinks resolved, so the
        manifest and the edit-scope hook (which uses realpath) agree
    """
    folder = os.path.realpath(os.path.expanduser(path))
    if os.path.isfile(folder):
        folder = os.path.dirname(folder)  # a dragged file means its folder
    if not os.path.isdir(folder):
        raise ValueError(f"not a folder: {folder}")
    root = git(folder, "rev-parse", "--show-toplevel")
    if not root:
        raise ValueError(f"not inside a git repository: {folder} (is git installed, and is this the right folder?)")
    root = os.path.realpath(root)
    if root == os.path.realpath(os.path.expanduser("~")):
        raise ValueError("that folder resolves to your home directory (a dotfiles repo?); "
                         "a local install needs a project repository, or use --global")
    return root


def repo_status(root: str) -> str:
    branch = git(root, "rev-parse", "--abbrev-ref", "HEAD") or "?"
    dirty = bool(git(root, "status", "--porcelain"))
    return f"branch {branch}, {'uncommitted changes' if dirty else 'clean'}"


# ---------------------------------------------------------------- what goes where

def planned_copies(target: Target) -> list[tuple[str, str]]:
    """(source, destination) for every file the install owns."""
    pairs = []
    for sub in COPY_DIRS:
        root = os.path.join(REPO, sub)
        for dirpath, dirs, files in os.walk(root):
            if os.path.relpath(dirpath, REPO) == FACES_META and "types" in dirs:
                dirs.remove("types")
            for name in sorted(files):
                if name.startswith(".") or name.endswith(".pyc"):
                    continue
                src = os.path.join(dirpath, name)
                pairs.append((src, os.path.join(target.claude_dir, os.path.relpath(src, REPO))))
    pairs.append((os.path.join(REPO, "CLAUDE.md"), target.rules_file))
    return pairs


def render(src: str, target: Target) -> bytes:
    """File content as it should land in `target`; bytes, because the faces are pictures."""
    content = read_bytes(src)
    rel = os.path.relpath(src, REPO)
    if rel == "CLAUDE.md":  # the rules file never carries imports of its own
        lines = content.decode("utf-8").splitlines(True)
        content = "".join(line for line in lines if not line.startswith("@")).lstrip("\n").encode("utf-8")
    if target.kind == "local" and rel.startswith("agents" + os.sep):
        content = content.decode("utf-8").replace(HOME_PREFIX, LOCAL_PREFIX).encode("utf-8")
    return content


def fragment_for(target: Target) -> dict:
    fragment = read_json(FRAGMENT)
    if target.kind == "global":
        return fragment
    fragment = json.loads(json.dumps(fragment).replace(HOME_PREFIX, LOCAL_PREFIX))
    ask = fragment.get("permissions", {}).get("ask")
    if ask:
        fragment["permissions"]["ask"] = [rule for rule in ask if not rule.startswith("Edit(~/.claude/")]
    return fragment


def read_text(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def read_bytes(path: str) -> bytes:
    with open(path, "rb") as fh:
        return fh.read()


def digest(path: str) -> str | None:
    """Content fingerprint, so uninstall can tell whether a file changed after install."""
    if not os.path.exists(path):
        return None
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def read_json(path: str) -> dict:
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        try:
            return json.load(fh)
        except ValueError as err:
            sys.exit(f"{path} is not valid JSON ({err}). Fix it, then run install.py again; nothing was changed.")


def write_json(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")


def merge_settings(existing: dict, fragment: dict) -> dict:
    """Return a new settings dict: `existing` with `fragment` merged in.

    Must hold:
      - nothing the user already has is lost (their hooks, plugins, env, voice...)
      - fragment lists (permissions.deny / .ask, hook arrays) are added to the
        user's lists without creating duplicates, and running install twice
        gives the same result as running it once
      - fragment dicts merge recursively (hooks.Stop is added next to the
        user's existing hooks.PreToolUse; enabledPlugins gains one key)
      - a fragment scalar (model: "opus") replaces the user's value, except the
        keys in USER_CHOICE, which are only filled in when missing
    Neither input is mutated.
    """
    result = copy.deepcopy(existing)
    for key, value in fragment.items():
        current = result.get(key)
        if isinstance(value, dict) and isinstance(current, dict):
            result[key] = merge_settings(current, value)
        elif isinstance(value, list) and isinstance(current, list):
            merged = list(current)
            for item in value:
                if item not in merged:  # equality, so identical hook dicts count as duplicates
                    merged.append(item)
            result[key] = merged
        elif key not in USER_CHOICE or current is None:
            result[key] = copy.deepcopy(value)
    return result


def import_state(target: Target) -> str:
    """'same' when the CLAUDE.md already imports the rules, 'new' when the file is missing, else 'update'."""
    if not os.path.exists(target.claude_md):
        return "new"
    return "same" if target.import_line in read_text(target.claude_md).splitlines() else "update"


# ---------------------------------------------------------------- actions

def install(target: Target, dry_run: bool) -> None:
    pairs = planned_copies(target)
    print(f"{'Would copy' if dry_run else 'Copying'} {len(pairs)} files into {target.claude_dir}")
    for src, dst in pairs:
        content = render(src, target)
        state = "new" if not os.path.exists(dst) else ("same" if read_bytes(dst) == content else "update")
        print(f"  [{state:6}] {os.path.relpath(dst, target.claude_dir)}")
        if dry_run:
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as fh:
            fh.write(content)
        if dst.startswith(os.path.join(target.claude_dir, "hooks")):
            os.chmod(dst, os.stat(dst).st_mode | stat.S_IXUSR)

    previous = read_json(target.manifest)
    claude_md_created = previous.get("claude_md_created", False)
    state = import_state(target)
    print(f"  [{state:6}] {os.path.relpath(target.claude_md, os.path.dirname(target.claude_dir))}  ({target.import_line})")
    if not dry_run and state != "same":
        claude_md_created = claude_md_created or state == "new"
        text = read_text(target.claude_md) if state == "update" else ""
        with open(target.claude_md, "w", encoding="utf-8") as fh:
            fh.write((text.rstrip("\n") + "\n\n" if text else "") + target.import_line + "\n")

    existing = read_json(target.settings)
    merged = merge_settings(existing, fragment_for(target))
    changed = merged != existing
    print(f"{os.path.basename(target.settings)}: {('would change' if dry_run else 'updated') if changed else 'unchanged'}"
          f" (deny rules: {len(merged.get('permissions', {}).get('deny', []))},"
          f" ask rules: {len(merged.get('permissions', {}).get('ask', []))}; your model and plugins are untouched)")
    if dry_run:
        print("Dry run only; nothing changed.")
        return

    settings_created = previous.get("settings_created", not os.path.exists(target.settings))
    backup = target.settings + BACKUP_SUFFIX
    if os.path.exists(target.settings) and not settings_created and not os.path.exists(backup):
        shutil.copy2(target.settings, backup)
        print(f"  backed up {os.path.basename(target.settings)} → {os.path.basename(backup)}")
    if changed:
        write_json(target.settings, merged)
    write_json(target.manifest, {
        "repo": REPO,
        "kind": target.kind,
        "files": sorted(dst for _src, dst in pairs),
        "settings": target.settings,
        "settings_created": settings_created,
        "settings_backup": backup if os.path.exists(backup) else None,
        "claude_md": target.claude_md,
        "claude_md_created": claude_md_created,
        "import_line": target.import_line,
        "settings_digest": digest(target.settings),
    })
    print(f"manifest written: {target.manifest}")
    if target.kind == "local":
        print(f"Local install done. Open {target.describe()} with claude and accept the trust dialog once;"
              " project agent hooks only run after that.")
        if target.settings.endswith("settings.local.json"):
            print("Reminder: this installer does not touch .gitignore. settings.local.json and the other files"
                  " under .claude/ are in your tree; ignore .claude/ yourself if they must stay private.")
    else:
        print("Done.")


def check(target: Target) -> int:
    drift = 0
    for src, dst in planned_copies(target):
        if not os.path.exists(dst):
            print(f"  missing : {os.path.relpath(dst, target.claude_dir)}")
            drift += 1
        elif read_bytes(dst) != render(src, target):
            print(f"  differs : {os.path.relpath(dst, target.claude_dir)}")
            drift += 1
    if import_state(target) != "same":
        print(f"  {target.claude_md} does not import {target.import_line}")
        drift += 1
    if merge_settings(read_json(target.settings), fragment_for(target)) != read_json(target.settings):
        print(f"  {os.path.basename(target.settings)} lacks part of settings.fragment.json")
        drift += 1
    print("No drift." if drift == 0 else f"{drift} item(s) drifted; run install.py again to resync.")
    return 0 if drift == 0 else 1


def keep_edits(path: str, installed_digest: str | None) -> None:
    """Before a file is restored or removed: if it changed after install, keep a copy."""
    if installed_digest and os.path.exists(path) and digest(path) != installed_digest:
        shutil.copy2(path, path + ".factory-removed")
        print(f"  {os.path.basename(path)} changed after install; your version is kept as"
              f" {os.path.basename(path)}.factory-removed")


def uninstall(target: Target) -> None:
    manifest = read_json(target.manifest)
    if not manifest:
        print(f"No manifest at {target.manifest}; nothing to uninstall.")
        return
    for path in manifest.get("files", []):
        if os.path.exists(path):
            os.remove(path)
            print(f"  removed {os.path.relpath(path, target.claude_dir)}")
    meta = os.path.join(target.claude_dir, FACES_META)
    if os.path.join(meta, "plugin.json") in manifest.get("files", []):  # only when this install put the mod there
        shutil.rmtree(os.path.join(meta, "types"), ignore_errors=True)
    for sub in COPY_DIRS:
        for dirpath, _dirs, _files in os.walk(os.path.join(target.claude_dir, sub), topdown=False):
            if not os.listdir(dirpath):  # re-check: the walk's lists predate the removals above
                os.rmdir(dirpath)

    settings = manifest.get("settings", target.settings)
    backup = manifest.get("settings_backup")
    keep_edits(settings, manifest.get("settings_digest"))
    if backup and os.path.exists(backup):
        shutil.move(backup, settings)
        print(f"  restored {os.path.basename(settings)} from backup")
    elif manifest.get("settings_created") and os.path.exists(settings):
        os.remove(settings)
        print(f"  removed {os.path.basename(settings)} (created by install)")

    rules_backup = manifest.get("claude_md_backup")  # installs before 2026-11-08 replaced the global CLAUDE.md
    if rules_backup and os.path.exists(rules_backup):
        keep_edits(target.claude_md, manifest.get("rules_digest"))
        shutil.move(rules_backup, target.claude_md)
        print("  restored CLAUDE.md from backup")
    else:
        claude_md = manifest.get("claude_md") or target.claude_md
        import_line = manifest.get("import_line", target.import_line)
        if os.path.exists(claude_md):
            lines = [line for line in read_text(claude_md).splitlines(True) if line.rstrip("\n") != import_line]
            text = "".join(lines).rstrip("\n") + "\n" if "".join(lines).strip() else ""
            if manifest.get("claude_md_created") and not text:
                os.remove(claude_md)
                print("  removed CLAUDE.md (created by install)")
            else:
                with open(claude_md, "w", encoding="utf-8") as fh:
                    fh.write(text)
                print(f"  removed {import_line} from CLAUDE.md")
    os.remove(target.manifest)
    if target.kind == "local" and not os.listdir(target.claude_dir):
        os.rmdir(target.claude_dir)
    print("Uninstalled.")


PROJECT_KIT = (("project/skills", "skills"), ("project/hooks", "hooks"), ("project/rules", "rules"))


def install_kit(project: str, force: bool) -> None:
    project = os.path.abspath(os.path.expanduser(project))
    if not os.path.isdir(project):
        print(f"not a directory: {project}")
        sys.exit(2)
    target_root = os.path.join(project, ".claude")
    copied = kept = 0
    for src_name, dst_name in PROJECT_KIT:
        src_root = os.path.join(REPO, src_name)
        for dirpath, _dirs, files in os.walk(src_root):
            for name in sorted(files):
                if name.startswith(".") or name.endswith(".pyc"):
                    continue
                src = os.path.join(dirpath, name)
                rel = os.path.relpath(src, src_root)
                dst = os.path.join(target_root, dst_name, rel)
                if os.path.exists(dst) and not force:
                    state = "same" if read_text(src) == read_text(dst) else "kept (differs; --force to overwrite)"
                    kept += 1
                else:
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copy2(src, dst)
                    if dst_name == "hooks":
                        os.chmod(dst, os.stat(dst).st_mode | stat.S_IXUSR)
                    state = "copied"
                    copied += 1
                print(f"  [{state}] .claude/{dst_name}/{rel}")
    print(f"Project kit → {target_root}: {copied} copied, {kept} already present.")


def remove_kit(project: str) -> None:
    """Delete kit files still identical to this repo's copies; keep and list edited ones."""
    project = os.path.abspath(os.path.expanduser(project))
    target_root = os.path.join(project, ".claude")
    removed = kept = 0
    for src_name, dst_name in PROJECT_KIT:
        src_root = os.path.join(REPO, src_name)
        for dirpath, _dirs, files in os.walk(src_root):
            for name in sorted(files):
                if name.startswith(".") or name.endswith(".pyc"):
                    continue
                src = os.path.join(dirpath, name)
                rel = os.path.relpath(src, src_root)
                dst = os.path.join(target_root, dst_name, rel)
                if not os.path.exists(dst):
                    continue
                if read_text(src) == read_text(dst):
                    os.remove(dst)
                    removed += 1
                    print(f"  [removed] .claude/{dst_name}/{rel}")
                else:
                    kept += 1
                    print(f"  [kept   ] .claude/{dst_name}/{rel}  (edited since it was copied)")
        for dirpath, _dirs, _files in os.walk(os.path.join(target_root, dst_name), topdown=False):
            if not os.listdir(dirpath):
                os.rmdir(dirpath)
    print(f"Project kit ← {target_root}: {removed} removed, {kept} kept.")
    print("Not touched: .claude/factory.json, .claude/settings.json, CLAUDE.md, docs/planning/."
          " /onboard wrote those with your approval; they are yours to keep or delete.")


# ---------------------------------------------------------------- command line

def ask(prompt: str, default: str) -> str:
    answer = input(prompt).strip()
    return answer or default


def confirm(prompt: str) -> None:
    if ask(prompt, "n").lower() != "y":
        print("Nothing changed.")
        sys.exit(0)


def ask_repo() -> str:
    print("\nWhich repository?")
    print("  Press Enter to use the current folder, or paste a path.")
    print("  Tip: in another terminal, cd into the repo and run `pwd`, or drag the folder")
    print("  from your file manager into this window to paste its path.")
    while True:
        try:
            return find_repo(ask(f"Path [{os.getcwd()}]: ", os.getcwd()))
        except ValueError as err:
            print(f"  {err}")


def settings_undo(manifest: dict) -> str:
    name = os.path.basename(manifest.get("settings", "settings.json"))
    if manifest.get("settings_backup"):
        return f"restores {name} from its pre-install backup (edits made since are kept as {name}.factory-removed)"
    if manifest.get("settings_created"):
        return f"removes {name}, which the install created"
    return f"leaves {name} as it is"


def dialogue(home: str | None = None) -> tuple[str, Target]:
    """Interactive entry point: returns ("install" | "uninstall", target) after the user confirms."""
    print("What do you want to do?")
    print("  1) install globally   — ~/.claude, every repo on this machine")
    print("  2) install locally    — one repository only")
    print("  3) remove             — undo an earlier install")
    choice = ask("Choice [1]: ", "1")

    if choice == "3":
        print("\nRemove which install?")
        print("  1) global (~/.claude)")
        print("  2) local (one repository)")
        target = global_target(home) if ask("Choice [1]: ", "1") != "2" else local_target(ask_repo())
        manifest = read_json(target.manifest)
        if not manifest:
            print(f"No factory install found at {target.describe()}. Nothing changed.")
            sys.exit(0)
        print(f"\nThis removes {len(manifest.get('files', []))} files under {target.claude_dir},")
        print(f"  {settings_undo(manifest)},")
        if manifest.get("claude_md_backup"):
            print("  and restores CLAUDE.md from its pre-install backup.")
        else:
            print(f"  and drops the line {manifest.get('import_line', target.import_line)} from {manifest.get('claude_md')}.")
        print("Files you added yourself are not touched.")
        confirm("Remove? [y/N]: ")
        return "uninstall", target

    if choice != "2":
        return "install", global_target(home)
    root = ask_repo()
    print(f"\nFound git repository: {root}   ({repo_status(root)})")
    print("Settings: 1) shared (.claude/settings.json)  2) private (.claude/settings.local.json)")
    private = ask("Choice [1]: ", "1") == "2"
    confirm("Install here? [y/N]: ")
    return "install", local_target(root, private)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     usage=argparse.SUPPRESS)
    parser.add_argument("--global", dest="global_", action="store_true")
    parser.add_argument("--local", nargs="?", const=".", metavar="REPO")
    parser.add_argument("--private", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--kit", metavar="REPO")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--remove", action="store_true", help="with --kit: remove unchanged kit files")
    args = parser.parse_args()

    if args.remove and not args.kit:
        parser.error("--remove goes with --kit; use --uninstall to remove the factory itself")
    if args.kit:
        remove_kit(args.kit) if args.remove else install_kit(args.kit, args.force)
        return
    if args.global_ and args.local is not None:
        parser.error("choose --global or --local, not both")
    if sum((args.dry_run, args.check, args.uninstall)) > 1:
        parser.error("choose one of --dry-run, --check, --uninstall")

    action = "uninstall" if args.uninstall else "check" if args.check else "install"
    try:
        if args.local is not None:
            target = local_target(find_repo(args.local), args.private)
        elif args.global_ or args.dry_run or args.check or args.uninstall:
            target = global_target()
        else:
            action, target = dialogue()
    except ValueError as err:
        print(err)
        sys.exit(2)
    except (EOFError, KeyboardInterrupt):
        print("\nNothing changed.")
        sys.exit(0)

    if action == "uninstall":
        uninstall(target)
    elif action == "check":
        sys.exit(check(target))
    else:
        install(target, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
