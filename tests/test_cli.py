"""
End-to-end integration tests for CLI commands.
"""

import os
import subprocess
import tempfile
import unittest


class TestCLI(unittest.TestCase):

    def test_cli_check_and_fix_workflow(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            report_json = os.path.join(tmpdir, "report.json")
            report_html = os.path.join(tmpdir, "report.html")
            fixed_arb = os.path.join(tmpdir, "intl_kk_fixed.arb")
            lat_arb = os.path.join(tmpdir, "intl_kk_lat.arb")

            # 1. Run check
            cmd_check = [
                "py", "-m", "locqa.cli", "check",
                "--source", "intl_ru.arb",
                "--target", "intl_kk.arb",
                "--glossary", "glossary.csv",
                "--out", report_json,
                "--html", report_html
            ]
            res_check = subprocess.run(cmd_check, capture_output=True, text=True)
            self.assertEqual(res_check.returncode, 0, f"Check failed: {res_check.stderr}")
            self.assertTrue(os.path.exists(report_json))
            self.assertTrue(os.path.exists(report_html))

            # 2. Run fix
            cmd_fix = [
                "py", "-m", "locqa.cli", "fix",
                "--input", "intl_kk.arb",
                "--report", report_json,
                "--out", fixed_arb
            ]
            res_fix = subprocess.run(cmd_fix, capture_output=True, text=True)
            self.assertEqual(res_fix.returncode, 0, f"Fix failed: {res_fix.stderr}")
            self.assertTrue(os.path.exists(fixed_arb))

            # 3. Run transliterate
            cmd_trans = [
                "py", "-m", "locqa.cli", "transliterate",
                "--input", "intl_kk.arb",
                "--out", lat_arb
            ]
            res_trans = subprocess.run(cmd_trans, capture_output=True, text=True)
            self.assertEqual(res_trans.returncode, 0, f"Transliterate failed: {res_trans.stderr}")
            self.assertTrue(os.path.exists(lat_arb))


if __name__ == "__main__":
    unittest.main()
