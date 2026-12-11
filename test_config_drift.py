import subprocess
import sys
import unittest

from config_drift import compare


class DriftTests(unittest.TestCase):
    def test_escape_paths_and_ignore_subtrees(self):
        before = {"build": {"id": "one"}, "a/b~c": [1, True]}
        after = {"build": {"id": "two"}, "a/b~c": [2, 1, "new"]}
        self.assertEqual(list(compare(before, after, {"/build"})), [
            {"path": "/a~1b~0c/0", "change": "modified"},
            {"path": "/a~1b~0c/1", "change": "type-changed"},
            {"path": "/a~1b~0c/2", "change": "added"},
        ])

    def test_cli_exit_codes_and_does_not_print_values(self):
        command = [sys.executable, "config_drift.py"]
        drift = subprocess.run(command + ["baseline.json", "current.json", "--format", "json"],
                               capture_output=True, text=True)
        self.assertEqual(drift.returncode, 1)
        self.assertIn("/build/revision", drift.stdout)
        self.assertNotIn("example-a", drift.stdout)
        equal = subprocess.run(command + ["baseline.json", "baseline.json"], capture_output=True)
        self.assertEqual(equal.returncode, 0)
        invalid = subprocess.run(command + ["baseline.json", "missing.json"], capture_output=True)
        self.assertEqual(invalid.returncode, 2)


if __name__ == "__main__":
    unittest.main()
