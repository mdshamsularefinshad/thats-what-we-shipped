"""Skill header commands (!`...`) must not use command substitution.

A hook that rewrites commands (a token-saving wrapper, for example) can reformat
their output, so a path built from $(...) inside a header breaks silently.

    python3 -m unittest -v tests/test_skill_headers.py
"""

import glob
import os
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEADER = re.compile(r"!`([^`]*)`")
BAD_HEADER = 'Last synced commit: !`cat "$(ls -d docs 2>/dev/null || echo notes)/.marker" 2>/dev/null || echo "none"`'


def header_commands(text: str) -> list[str]:
    return HEADER.findall(text)


class SkillHeaders(unittest.TestCase):
    def test_detector_flags_command_substitution(self):
        self.assertIn("$(", header_commands(BAD_HEADER)[0])

    def test_no_command_substitution_in_headers(self):
        paths = glob.glob(os.path.join(REPO, "**", "SKILL.md"), recursive=True)
        self.assertTrue(paths, "no SKILL.md found; the scan is looking in the wrong place")
        for path in paths:
            with open(path, encoding="utf-8") as fh:
                for command in header_commands(fh.read()):
                    self.assertNotIn("$(", command, os.path.relpath(path, REPO))


if __name__ == "__main__":
    unittest.main()
