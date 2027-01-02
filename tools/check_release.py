#!/usr/bin/env python3
"""Consistency check for a Reflexor releases repository.

Checks, with the Python standard library only:
  1. Every github.com/Reflexor-app/... download link in README.md has the
     right shape (.../releases/latest/download/<file> or
     .../releases/download/<tag>/<file>) and names a file that exists in the
     latest release.
  2. Every file mentioned in README.md as a release artifact exists.
  3. SHA256SUMS lists every published binary asset, and each hash matches the
     sha256 digest GitHub reports for that asset.
  4. release-manifest.json (and update-feed.json, when published) agree with
     SHA256SUMS and point only at assets that exist.
  5. sbom.json, when published, is a CycloneDX JSON document; if SHA256SUMS
     lists it, its hash matches both the file and the GitHub digest.

Usage: check_release.py OWNER/REPO [README.md]
Set GITHUB_TOKEN to avoid the unauthenticated rate limit.
Exit code 0 = all checks passed, 1 = at least one failure.
"""
import hashlib
import json
import os
import re
import sys
import urllib.request

API = "https://api.github.com"
META = {"SHA256SUMS", "release-manifest.json", "update-feed.json", "sbom.json"}


def http_get(url, accept="application/vnd.github+json"):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "release-check"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith(API):
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def latest_release(repo):
    return json.loads(http_get(f"{API}/repos/{repo}/releases/latest"))


def asset_text(repo, asset):
    return http_get(f"{API}/repos/{repo}/releases/assets/{asset['id']}",
                    accept="application/octet-stream").decode("utf-8")


def parse_sums(text):
    sums = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        digest, _, name = line.partition("  ")
        sums[name.lstrip("*")] = digest.lower()
    return sums


def walk_json(node):
    """Yield every dict in a JSON tree."""
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from walk_json(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk_json(value)


def check_readme(repo, readme_text, assets, tag):
    errors = []
    owner = repo.split("/")[0]
    link_re = re.compile(r"https://github\.com/%s/[^\s)\"'<>]+" % re.escape(owner), re.I)
    for url in sorted(set(link_re.findall(readme_text))):
        path = url.split("github.com/", 1)[1]
        parts = path.split("/")
        if "download" not in parts:
            continue
        m_latest = re.fullmatch(r"[^/]+/[^/]+/releases/latest/download/([^/?#]+)", path)
        m_tag = re.fullmatch(r"[^/]+/[^/]+/releases/download/([^/]+)/([^/?#]+)", path)
        if m_latest:
            name = m_latest.group(1)
        elif m_tag:
            name = m_tag.group(2)
        else:
            errors.append(f"README link has a malformed download path (404 on GitHub): {url}")
            continue
        if f"{parts[0]}/{parts[1]}".lower() == repo.lower() and name not in assets:
            errors.append(f"README links to {name}, which is not in release {tag}: {url}")
    # Plain artifact names written in backticks, e.g. `reflexor-cli-linux-x64.deb`.
    # Only names with the same prefix as the published binaries count, so a
    # file inside an archive (say `reflexor-ide.exe`) is not taken for one.
    common = os.path.commonprefix([a for a in assets if a not in META])
    # Keep the product part only ("reflexor-cli-", "Reflexor-IDE-").
    prefix = "-".join(common.split("-")[:2]) + "-" if common.count("-") >= 2 else common
    for name in sorted(set(re.findall(r"`([A-Za-z0-9._-]+\.(?:exe|zip|pkg|deb|tar\.gz))`", readme_text))):
        if prefix and name.startswith(prefix) and name not in assets:
            errors.append(f"README names artifact {name}, which is not in release {tag}")
    binaries = sorted(a for a in assets if a not in META)
    undocumented = [a for a in binaries if a not in readme_text]
    return errors, undocumented


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    repo = sys.argv[1]
    readme_path = sys.argv[2] if len(sys.argv) > 2 else "README.md"
    rel = latest_release(repo)
    tag = rel["tag_name"]
    assets = {a["name"]: a for a in rel["assets"]}
    errors, warnings = [], []

    with open(readme_path, encoding="utf-8") as fh:
        readme_errors, undocumented = check_readme(repo, fh.read(), assets, tag)
    errors += readme_errors
    warnings += [f"published asset not mentioned in README: {n}" for n in undocumented]

    if "SHA256SUMS" not in assets:
        errors.append(f"release {tag} has no SHA256SUMS")
        sums = {}
    else:
        sums = parse_sums(asset_text(repo, assets["SHA256SUMS"]))
        for name, asset in assets.items():
            if name in META:
                continue
            if name not in sums:
                errors.append(f"{name} is published but missing from SHA256SUMS")
                continue
            digest = (asset.get("digest") or "").removeprefix("sha256:").lower()
            if digest and digest != sums[name]:
                errors.append(f"{name}: SHA256SUMS says {sums[name]}, GitHub digest is {digest}")
        extra = [n for n in sums if n not in assets]
        if extra:
            warnings.append("SHA256SUMS lists files that are not release assets "
                            f"(harmless, but confusing for grep checks): {len(extra)} e.g. {extra[0]}")

    if "sbom.json" in assets:
        sbom = assets["sbom.json"]
        data = http_get(f"{API}/repos/{repo}/releases/assets/{sbom['id']}",
                        accept="application/octet-stream")
        try:
            doc = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            errors.append(f"sbom.json is not valid JSON: {exc}")
        else:
            if not isinstance(doc, dict) or doc.get("bomFormat") != "CycloneDX":
                errors.append('sbom.json does not have bomFormat "CycloneDX"')
        if "sbom.json" in sums:
            actual = hashlib.sha256(data).hexdigest()
            if actual != sums["sbom.json"]:
                errors.append(f"sbom.json: SHA256SUMS says {sums['sbom.json']}, file hashes to {actual}")
            digest = (sbom.get("digest") or "").removeprefix("sha256:").lower()
            if digest and digest != sums["sbom.json"]:
                errors.append(f"sbom.json: SHA256SUMS says {sums['sbom.json']}, GitHub digest is {digest}")
        elif "SHA256SUMS" in assets:
            warnings.append("sbom.json is not listed in SHA256SUMS, so its hash is not checked")

    for meta in ("release-manifest.json", "update-feed.json"):
        if meta not in assets:
            continue
        doc = json.loads(asset_text(repo, assets[meta]))
        version = doc.get("version")
        if version and f"v{version}" != tag and version != tag:
            errors.append(f"{meta} version {version} does not match tag {tag}")
        for node in walk_json(doc):
            digest = node.get("sha256")
            if not isinstance(digest, str):
                continue
            for key in ("stable_filename", "filename"):
                name = node.get(key)
                if name in assets:
                    break
            else:
                name = node.get("stable_filename") or node.get("filename")
                errors.append(f"{meta} names {name}, which is not a release asset")
                continue
            if sums.get(name) and sums[name] != digest.lower():
                errors.append(f"{meta}: {name} hash differs from SHA256SUMS")
            url = node.get("url")
            if url and not url.endswith("/" + name):
                errors.append(f"{meta}: url for {name} points elsewhere: {url}")

    print(f"{repo} {tag}: {len(assets)} assets, {len(sums)} SHA256SUMS lines")
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"FAIL  {e}")
    print("OK" if not errors else f"{len(errors)} failure(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
