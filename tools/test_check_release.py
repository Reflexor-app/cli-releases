"""Offline tests for check_release.py. Run: python3 -m unittest tools/test_check_release.py"""
import contextlib
import hashlib
import io
import json
import os
import sys
import unittest
from unittest import mock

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



def sha(data):
    return hashlib.sha256(data).hexdigest()


SBOM = json.dumps({"bomFormat": "CycloneDX", "specVersion": "1.5", "components": []}).encode()


class FakeRelease:
    """A release served by a fake http_get, so main() runs without the network."""

    def __init__(self, files, sums_names=None, tag="v1.0.0", digests=None):
        # files: name -> bytes. sums_names: names listed in SHA256SUMS (default:
        # every non-metadata file). digests: name -> GitHub digest override.
        self.files = dict(files)
        names = sums_names if sums_names is not None else [n for n in files if n not in cr.META]
        self.files["SHA256SUMS"] = "".join(f"{sha(files[n])}  {n}\n" for n in names).encode()
        self.assets = []
        for i, (name, data) in enumerate(sorted(self.files.items())):
            digest = (digests or {}).get(name, "sha256:" + sha(data))
            self.assets.append({"id": i, "name": name, "digest": digest})
        self.by_id = {a["id"]: self.files[a["name"]] for a in self.assets}
        self.tag = tag

    def http_get(self, url, accept=None):
        if url.endswith("/releases/latest"):
            return json.dumps({"tag_name": self.tag, "assets": self.assets}).encode()
        return self.by_id[int(url.rsplit("/", 1)[1])]

    def run(self, readme="`reflexor-cli-linux-x64.deb`"):
        out = io.StringIO()
        with mock.patch.object(cr, "http_get", self.http_get), \
                mock.patch("builtins.open", mock.mock_open(read_data=readme)), \
                mock.patch.object(sys, "argv", ["check_release.py", REPO, "README.md"]), \
                contextlib.redirect_stdout(out):
            code = cr.main()
        return code, out.getvalue()


DEB = b"deb bytes"


def manifest():
    doc = {"version": "1.0.0", "assets": [
        {"filename": "reflexor-cli-linux-x64.deb", "sha256": sha(DEB)}]}
    return json.dumps(doc).encode()


class ReleaseWithSbom(unittest.TestCase):
    def files(self, sbom=SBOM):
        files = {"reflexor-cli-linux-x64.deb": DEB, "release-manifest.json": manifest()}
        if sbom is not None:
            files["sbom.json"] = sbom
        return files

    def test_release_without_sbom_still_passes(self):
        code, out = FakeRelease(self.files(sbom=None)).run()
        self.assertEqual(code, 0, out)
        self.assertNotIn("sbom", out)

    def test_sbom_listed_in_sums_passes(self):
        code, out = FakeRelease(self.files(), ["reflexor-cli-linux-x64.deb", "sbom.json"]).run()
        self.assertEqual(code, 0, out)
        self.assertNotIn("WARN", out)

    def test_sbom_not_listed_in_sums_is_not_a_failure(self):
        code, out = FakeRelease(self.files(), ["reflexor-cli-linux-x64.deb"]).run()
        self.assertEqual(code, 0, out)
        self.assertNotIn("missing from SHA256SUMS", out)
        self.assertIn("WARN  sbom.json is not listed in SHA256SUMS", out)

    def test_sbom_not_required_in_manifest_or_readme(self):
        code, out = FakeRelease(self.files(), ["reflexor-cli-linux-x64.deb", "sbom.json"]).run()
        self.assertEqual(code, 0, out)
        self.assertNotIn("not mentioned in README", out)

    def test_sbom_hash_mismatch_with_sums_fails(self):
        rel = FakeRelease(self.files(), ["reflexor-cli-linux-x64.deb", "sbom.json"])
        rel.files["SHA256SUMS"] = rel.files["SHA256SUMS"].replace(sha(SBOM).encode(), b"0" * 64)
        rel.by_id = {a["id"]: rel.files[a["name"]] for a in rel.assets}
        code, out = rel.run()
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL  sbom.json", out)

    def test_sbom_github_digest_mismatch_fails(self):
        rel = FakeRelease(self.files(), ["reflexor-cli-linux-x64.deb", "sbom.json"],
                          digests={"sbom.json": "sha256:" + "1" * 64})
        code, out = rel.run()
        self.assertEqual(code, 1, out)
        self.assertIn("GitHub digest", out)

    def test_sbom_not_json_fails(self):
        code, out = FakeRelease(self.files(sbom=b"not json"), ["reflexor-cli-linux-x64.deb"]).run()
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL  sbom.json is not valid JSON", out)

    def test_sbom_wrong_format_fails(self):
        other = json.dumps({"spdxVersion": "SPDX-2.3"}).encode()
        code, out = FakeRelease(self.files(sbom=other), ["reflexor-cli-linux-x64.deb"]).run()
        self.assertEqual(code, 1, out)
        self.assertIn("CycloneDX", out)

    def test_binary_missing_from_sums_still_fails_with_sbom(self):
        code, out = FakeRelease(self.files(), ["sbom.json"]).run()
        self.assertEqual(code, 1, out)
        self.assertIn("reflexor-cli-linux-x64.deb is published but missing from SHA256SUMS", out)

    def test_sbom_does_not_disable_backticked_artifact_check(self):
        assets = dict(ASSETS, **{"sbom.json": {}})
        errs = cr.check_readme(REPO, "`reflexor-cli-linux-arm64.deb`", assets, "v1")[0]
        self.assertTrue(errs)

    def test_sbom_not_reported_as_undocumented(self):
        assets = dict(ASSETS, **{"sbom.json": {}})
        _, undocumented = cr.check_readme(REPO, "`reflexor-cli-linux-x64.deb`", assets, "v1")
        self.assertEqual(undocumented, ["reflexor-cli-linux-x64.tar.gz"])


if __name__ == "__main__":
    unittest.main()
