"""Offline tests for check_release.py. Run: python3 -m unittest tools/test_check_release.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_release as cr  # noqa: E402

ASSETS = {n: {} for n in [
    "reflexor-cli-linux-x64.tar.gz", "reflexor-cli-linux-x64.deb",
    "SHA256SUMS", "release-manifest.json",
]}
REPO = "Reflexor-app/cli-releases"


class ReadmeLinks(unittest.TestCase):
    def errors(self, text):
        return cr.check_readme(REPO, text, ASSETS, "v1")[0]

    def test_good_latest_link(self):
        url = "https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-linux-x64.deb"
        self.assertEqual(self.errors(f"[x]({url})"), [])

    def test_missing_releases_segment_is_caught(self):
        url = "https://github.com/Reflexor-app/cli-releases/latest/download/reflexor-cli-linux-x64.tar.gz"
        errs = self.errors(f"[x]({url})")
        self.assertEqual(len(errs), 1)
        self.assertIn("malformed", errs[0])

    def test_link_to_missing_asset_is_caught(self):
        url = "https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-linux-riscv.deb"
        self.assertIn("not in release", self.errors(f"[x]({url})")[0])

    def test_tagged_link(self):
        url = "https://github.com/Reflexor-app/cli-releases/releases/download/v1/reflexor-cli-linux-x64.deb"
        self.assertEqual(self.errors(url), [])

    def test_other_repo_link_not_checked_against_these_assets(self):
        url = "https://github.com/Reflexor-app/ide-releases/releases/latest/download/Reflexor-IDE-linux-x64.deb"
        self.assertEqual(self.errors(url), [])

    def test_backticked_artifact_names(self):
        self.assertEqual(self.errors("`reflexor-cli-linux-x64.deb`"), [])
        self.assertTrue(self.errors("`reflexor-cli-linux-arm64.deb`"))
        # A file inside an archive is not a release artifact.
        self.assertEqual(self.errors("`reflexor.exe`"), [])

    def test_undocumented_assets_reported(self):
        _, undocumented = cr.check_readme(REPO, "`reflexor-cli-linux-x64.deb`", ASSETS, "v1")
        self.assertEqual(undocumented, ["reflexor-cli-linux-x64.tar.gz"])


class Sums(unittest.TestCase):
    def test_parse(self):
        sums = cr.parse_sums("AB  one.deb\nef  *three.pkg\n")
        self.assertEqual(sums, {"one.deb": "ab", "three.pkg": "ef"})


if __name__ == "__main__":
    unittest.main()
