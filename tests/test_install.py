"""Tests for install.py: settings merge, global and local targets, uninstall, repo lookup.

    python3 -m unittest -v tests/test_install.py
"""

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("install", os.path.join(ROOT, "install.py"))
install = importlib.util.module_from_spec(spec)
sys.modules["install"] = install  # dataclasses resolve postponed annotations through sys.modules
spec.loader.exec_module(install)


def quiet(fn, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*args, **kwargs)


def read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def read_json(path: str) -> dict:
    return json.loads(read(path))


class MergeSettings(unittest.TestCase):
    USER = {
        "model": "sonnet",
        "voice": "x",
        "permissions": {"deny": ["Read(mine)"]},
        "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "rtk hook claude"}]}]},
    }

    def test_idempotent_and_preserving(self):
        fragment = install.read_json(install.FRAGMENT)
        once = install.merge_settings(self.USER, fragment)
        twice = install.merge_settings(once, fragment)
        self.assertEqual(once, twice)
        self.assertEqual(once["voice"], "x")
        self.assertIn("Read(mine)", once["permissions"]["deny"])
        self.assertEqual(once["hooks"]["PreToolUse"][0]["hooks"][0]["command"], "rtk hook claude")
        self.assertEqual(once["model"], "sonnet")  # the fragment never sets a model
        self.assertNotIn("model", fragment)
        self.assertNotIn("enabledPlugins", fragment)
        self.assertEqual(self.USER["model"], "sonnet")  # inputs are not mutated

    def test_output_style_is_filled_in_but_never_replaced(self):
        fragment = install.read_json(install.FRAGMENT)
        self.assertEqual(install.merge_settings({}, fragment)["outputStyle"], "Michael")
        chosen = install.merge_settings({"outputStyle": "default"}, fragment)
        self.assertEqual(chosen["outputStyle"], "default")

    def test_output_style_name_matches_the_shipped_file(self):
        style = install.read_json(install.FRAGMENT)["outputStyle"]
        head = read(os.path.join(ROOT, "output-styles", "michael.md")).split("---")[1]
        self.assertIn(f"\nname: {style}\n", head)  # Claude Code matches the case too
        self.assertIn("\nkeep-coding-instructions: true\n", head)


class TempRepo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = os.path.realpath(self.tmp.name)
        self.repo = os.path.join(self.base, "repo")
        os.makedirs(self.repo)
        subprocess.run(["git", "init", "-q", self.repo], check=True)

    def tearDown(self):
        self.tmp.cleanup()

    def path(self, rel: str) -> str:
        return os.path.join(self.repo, rel)

    def write(self, rel: str, text: str) -> None:
        os.makedirs(os.path.dirname(self.path(rel)), exist_ok=True)
        with open(self.path(rel), "w", encoding="utf-8") as fh:
            fh.write(text)


class LocalInstall(TempRepo):
    def test_rewrites_paths_strips_imports_and_adds_import_once(self):
        self.write("CLAUDE.md", "# My project\n")
        target = install.local_target(self.repo)
        quiet(install.install, target, False)
        quiet(install.install, target, False)  # second run must change nothing

        agent = read(self.path(".claude/agents/darryl-implementer.md"))
        self.assertIn('"$CLAUDE_PROJECT_DIR/.claude/hooks/edit_scope.py"', agent)
        self.assertNotIn("$HOME", agent)

        rules = read(self.path(".claude/michael.md"))
        self.assertTrue(rules.startswith("# "), rules[:40])
        self.assertFalse([line for line in rules.splitlines() if line.startswith("@")])

        claude_md = read(self.path("CLAUDE.md"))
        self.assertTrue(claude_md.startswith("# My project\n"))
        self.assertEqual(claude_md.splitlines().count(install.IMPORT_LINES["local"]), 1)

        settings = read_json(self.path(".claude/settings.json"))
        ask = settings["permissions"]["ask"]
        self.assertFalse([rule for rule in ask if rule.startswith("Edit(~/.claude/")])
        self.assertIn("Edit(.claude/**)", ask)
        commands = [h["command"] for group in settings["hooks"].values() for entry in group for h in entry["hooks"]]
        self.assertTrue(commands)
        self.assertTrue(all("$CLAUDE_PROJECT_DIR/.claude/hooks/" in c for c in commands), commands)
        self.assertNotIn("model", settings)  # the user's model and plugins are never touched
        self.assertNotIn("enabledPlugins", settings)
        self.assertTrue(os.access(self.path(".claude/hooks/bash_guard.py"), os.X_OK))
        self.assertFalse(os.path.exists(self.path(".claude/settings.local.json")))
        self.assertEqual(quiet(install.check, target), 0)

    def test_private_target_writes_settings_local(self):
        quiet(install.install, install.local_target(self.repo, private=True), False)
        self.assertTrue(os.path.exists(self.path(".claude/settings.local.json")))
        self.assertFalse(os.path.exists(self.path(".claude/settings.json")))

    def test_uninstall_restores_existing_files(self):
        self.write("CLAUDE.md", "# My project\n\nSome rules.\n")
        self.write(".claude/settings.json", json.dumps({"permissions": {"allow": ["Bash(ls)"]}}))
        target = install.local_target(self.repo)
        quiet(install.install, target, False)
        self.assertTrue(os.path.exists(self.path(".claude/settings.json.pre-factory")))
        self.assertIn(install.IMPORT_LINES["local"], read(self.path("CLAUDE.md")))

        quiet(install.uninstall, target)
        self.assertEqual(read(self.path("CLAUDE.md")), "# My project\n\nSome rules.\n")
        self.assertEqual(read_json(self.path(".claude/settings.json")), {"permissions": {"allow": ["Bash(ls)"]}})
        for rel in (".claude/agents", ".claude/skills", ".claude/hooks", ".claude/output-styles", ".claude/michael.md",
                    ".claude/settings.json.pre-factory", ".claude/.factory-manifest.json"):
            self.assertFalse(os.path.exists(self.path(rel)), rel)

    def test_uninstall_removes_created_files(self):
        target = install.local_target(self.repo)
        quiet(install.install, target, False)
        self.assertTrue(os.path.exists(self.path("CLAUDE.md")))
        quiet(install.uninstall, target)
        self.assertFalse(os.path.exists(self.path("CLAUDE.md")))
        self.assertFalse(os.path.exists(self.path(".claude")))

    def test_dry_run_touches_nothing(self):
        quiet(install.install, install.local_target(self.repo), True)
        self.assertFalse(os.path.exists(self.path(".claude")))
        self.assertFalse(os.path.exists(self.path("CLAUDE.md")))

    def test_uninstall_keeps_edits_made_after_install(self):
        original = {"permissions": {"allow": ["Bash(ls)"]}}
        self.write(".claude/settings.json", json.dumps(original))
        target = install.local_target(self.repo)
        quiet(install.install, target, False)
        edited = read_json(self.path(".claude/settings.json"))
        edited["env"] = {"X": "1"}
        install.write_json(self.path(".claude/settings.json"), edited)

        quiet(install.uninstall, target)
        self.assertEqual(read_json(self.path(".claude/settings.json")), original)
        self.assertEqual(read_json(self.path(".claude/settings.json.factory-removed"))["env"], {"X": "1"})


class FacesMod(TempRepo):
    """skills/factory-faces is a plugin folder: pictures, a dot folder, and types the engine generates."""
    MOD = os.path.join("skills", "factory-faces")
    TYPES = os.path.join(MOD, ".claude-plugin", "types")

    def setUp(self):
        super().setUp()
        self.home = os.path.join(self.base, "home")
        self.target = install.global_target(self.home)

    def put(self, *parts: str) -> str:
        path = os.path.join(self.home, *parts)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("x")
        return path

    def assert_mod_installed(self, claude_dir: str) -> None:
        source = os.path.join(ROOT, self.MOD, "faces")
        faces = sorted(os.listdir(source))
        self.assertEqual(len(faces), 8, faces)
        for name in faces:
            with open(os.path.join(source, name), "rb") as a, \
                    open(os.path.join(claude_dir, self.MOD, "faces", name), "rb") as b:
                self.assertEqual(a.read(), b.read(), name)
        self.assertTrue(os.path.exists(os.path.join(claude_dir, self.MOD, ".claude-plugin", "plugin.json")))

    def test_global_install_copies_it_and_check_sees_a_changed_picture(self):
        quiet(install.install, self.target, False)
        self.assert_mod_installed(self.home)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            install.install(self.target, False)
        self.assertNotIn("[new", out.getvalue())
        self.assertNotIn("[update", out.getvalue())
        self.assertEqual(quiet(install.check, self.target), 0)

        with open(os.path.join(self.home, self.MOD, "faces", "jim.png"), "ab") as fh:
            fh.write(b"\x00")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(install.check(self.target), 1)
        self.assertIn(os.path.join("faces", "jim.png"), out.getvalue())

    def test_local_install_copies_it(self):
        target = install.local_target(self.repo)
        quiet(install.install, target, False)
        self.assert_mod_installed(target.claude_dir)
        self.assertEqual(quiet(install.check, target), 0)

    def test_uninstall_removes_generated_types_and_no_other_folder(self):
        others = [self.put("skills", "wonka", "SKILL.md"),
                  self.put("skills", "other-mod", ".claude-plugin", "types", "index.d.ts")]
        quiet(install.install, self.target, False)
        self.put(self.TYPES, "claude-code", "index.d.ts")
        quiet(install.uninstall, self.target)
        self.assertFalse(os.path.exists(os.path.join(self.home, self.MOD)))
        for path in others:
            self.assertTrue(os.path.exists(path), path)

    def test_uninstall_leaves_a_same_named_folder_it_did_not_install(self):
        quiet(install.install, self.target, False)
        manifest = read_json(self.target.manifest)  # as written by an install from before the mod shipped
        manifest["files"] = [f for f in manifest["files"] if "factory-faces" not in f]
        install.write_json(self.target.manifest, manifest)
        own = self.put(self.TYPES, "index.d.ts")
        quiet(install.uninstall, self.target)
        self.assertTrue(os.path.exists(own))

    def test_generated_types_in_the_checkout_are_not_copied(self):
        checkout = os.path.join(self.base, "checkout")
        for rel in ("plugin.json", os.path.join("types", "index.d.ts")):
            path = os.path.join(checkout, self.MOD, ".claude-plugin", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w").close()
        with unittest.mock.patch.object(install, "REPO", checkout):
            copied = [os.path.relpath(src, checkout) for src, _dst in install.planned_copies(self.target)]
        self.assertEqual(copied, [os.path.join(self.MOD, ".claude-plugin", "plugin.json"), "CLAUDE.md"])


class Kit(TempRepo):
    def test_remove_deletes_unchanged_and_keeps_edited(self):
        quiet(install.install_kit, self.repo, False)
        tdd = self.path(".claude/skills/tdd/SKILL.md")
        self.assertTrue(os.path.exists(tdd))
        with open(tdd, "a", encoding="utf-8") as fh:
            fh.write("\n- test command: pytest -q\n")
        self.write(".claude/factory.json", "{}\n")

        quiet(install.remove_kit, self.repo)
        self.assertTrue(os.path.exists(tdd))
        self.assertFalse(os.path.exists(self.path(".claude/skills/verify")))
        self.assertFalse(os.path.exists(self.path(".claude/hooks")))
        self.assertFalse(os.path.exists(self.path(".claude/rules")))
        self.assertTrue(os.path.exists(self.path(".claude/factory.json")))


class Dialogue(TempRepo):
    def answers(self, *replies):
        replies = iter(replies)
        return unittest.mock.patch("builtins.input", lambda prompt="": next(replies))

    def test_remove_global_after_confirmation(self):
        home = os.path.join(self.base, "home")
        quiet(install.install, install.global_target(home), False)
        with self.answers("3", "1", "y"):
            action, target = quiet(install.dialogue, home)
        self.assertEqual((action, target.kind, target.claude_dir), ("uninstall", "global", home))

    def test_declining_changes_nothing(self):
        home = os.path.join(self.base, "home")
        quiet(install.install, install.global_target(home), False)
        with self.answers("3", "1", "n"), self.assertRaises(SystemExit):
            quiet(install.dialogue, home)
        self.assertTrue(os.path.exists(os.path.join(home, "agents", "erin-explorer.md")))

    def test_no_install_to_remove(self):
        with self.answers("3", "1"), self.assertRaises(SystemExit):
            quiet(install.dialogue, os.path.join(self.base, "empty"))


class GlobalInstall(TempRepo):
    def test_imports_rules_keeps_user_files_and_uninstalls(self):
        home = os.path.join(self.base, "home")
        os.makedirs(home)
        with open(os.path.join(home, "CLAUDE.md"), "w") as fh:
            fh.write("# my own rules\n\n- keep it short\n")
        install.write_json(os.path.join(home, "settings.json"), {"model": "sonnet", "voice": "x",
                                                                  "enabledPlugins": {"some-plugin@market": True}})
        target = install.global_target(home)
        quiet(install.install, target, False)
        quiet(install.install, target, False)  # second run: nothing duplicated

        agent = read(os.path.join(home, "agents", "darryl-implementer.md"))
        self.assertIn('"$HOME/.claude/hooks/edit_scope.py"', agent)
        claude_md = read(os.path.join(home, "CLAUDE.md"))
        self.assertTrue(claude_md.startswith("# my own rules\n"))  # the user's file is kept, not replaced
        self.assertEqual(claude_md.splitlines().count("@michael.md"), 1)
        rules = read(os.path.join(home, "michael.md"))
        self.assertIn("Michael", rules)
        self.assertFalse([line for line in rules.splitlines() if line.startswith("@")])
        settings = read_json(os.path.join(home, "settings.json"))
        self.assertEqual(settings["voice"], "x")
        self.assertEqual(settings["model"], "sonnet")  # untouched
        self.assertEqual(settings["enabledPlugins"], {"some-plugin@market": True})  # untouched
        self.assertIn("Edit(~/.claude/settings.json)", settings["permissions"]["ask"])
        self.assertEqual(quiet(install.check, target), 0)

        quiet(install.uninstall, target)
        self.assertEqual(read(os.path.join(home, "CLAUDE.md")), "# my own rules\n\n- keep it short\n")
        self.assertFalse(os.path.exists(os.path.join(home, "michael.md")))
        self.assertEqual(read_json(os.path.join(home, "settings.json")),
                         {"model": "sonnet", "voice": "x", "enabledPlugins": {"some-plugin@market": True}})
        self.assertFalse(os.path.exists(os.path.join(home, "agents")))
        self.assertFalse(os.path.exists(os.path.join(home, ".factory-manifest.json")))

    def test_global_without_existing_claude_md(self):
        home = os.path.join(self.base, "home2")
        target = install.global_target(home)
        quiet(install.install, target, False)
        self.assertEqual(read(os.path.join(home, "CLAUDE.md")), "@michael.md\n")
        quiet(install.uninstall, target)
        self.assertFalse(os.path.exists(os.path.join(home, "CLAUDE.md")))


class FindRepoHome(TempRepo):
    def test_home_directory_is_refused(self):
        with unittest.mock.patch.dict(os.environ, {"HOME": self.repo}):
            with self.assertRaises(ValueError):
                install.find_repo(self.repo)


class FindRepo(TempRepo):
    def test_subfolder_resolves_to_root(self):
        sub = self.path("backend/app")
        os.makedirs(sub)
        self.assertEqual(install.find_repo(sub), self.repo)

    def test_relative_path_from_inside_the_repo(self):
        before = os.getcwd()
        os.chdir(self.repo)
        try:
            self.assertEqual(install.find_repo("."), self.repo)
        finally:
            os.chdir(before)

    def test_rejects_missing_and_non_git_paths(self):
        with self.assertRaises(ValueError):
            install.find_repo(os.path.join(self.base, "nope"))
        plain = os.path.join(self.base, "plain")
        os.makedirs(plain)
        with self.assertRaises(ValueError):
            install.find_repo(plain)


if __name__ == "__main__":
    unittest.main()
