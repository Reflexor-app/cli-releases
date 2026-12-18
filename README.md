# Reflexor CLI Releases

This repository publishes the official native Reflexor CLI installers. The
CLI is proprietary and does not require Node.js or npm after installation.

## Available platforms

All six targets are published. Windows ARM64, Linux ARM64 and macOS Intel are available builds; tested support is not promised for every target.

- Windows 10/11 x64 — `reflexor-cli-windows-x64-setup.exe`
- Windows 10/11 ARM64 — `reflexor-cli-windows-arm64-setup.exe`
- Ubuntu/Debian Linux x64 — `reflexor-cli-linux-x64.deb`
- Other Linux x64 — `reflexor-cli-linux-x64.tar.gz`
- macOS Apple Silicon — `reflexor-cli-darwin-arm64.pkg`
- macOS Intel — `reflexor-cli-darwin-x64.pkg`
- Ubuntu/Debian Linux ARM64 — `reflexor-cli-linux-arm64.deb`
- Other Linux ARM64 — `reflexor-cli-linux-arm64.tar.gz`

## Downloads

The installers are not signed or notarized. macOS Gatekeeper and Windows SmartScreen warn on first open. On macOS, Control-click the package and choose Open. On Windows, choose More info, then Run anyway.

Use the latest release for your platform:

- [Windows x64 setup](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-windows-x64-setup.exe)
- [Windows ARM64 setup](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-windows-arm64-setup.exe)
- [Ubuntu/Debian Linux x64](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-linux-x64.deb)
- [Other Linux x64 archive](https://github.com/Reflexor-app/cli-releases/latest/download/reflexor-cli-linux-x64.tar.gz)
- [macOS Apple Silicon package](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-darwin-arm64.pkg)
- [macOS Intel package](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-darwin-x64.pkg)
- [Ubuntu/Debian Linux ARM64](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-linux-arm64.deb)
- [Other Linux ARM64 archive](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-linux-arm64.tar.gz)

Every release also includes `SHA256SUMS` and `release-manifest.json`.

## Linux archive installation

Extract the archive and place the bundle in a user-owned directory:

```bash
mkdir -p "$HOME/.local/reflexor-cli" "$HOME/.local/bin"
tar -xzf reflexor-cli-linux-x64.tar.gz -C "$HOME/.local/reflexor-cli"
ln -sf "$HOME/.local/reflexor-cli/reflexor" "$HOME/.local/bin/reflexor"
```

Add `$HOME/.local/bin` to `PATH` if it is not already present.

## Windows prerequisite

The Windows installer requires the Microsoft Visual C++ 2015–2022
Redistributable x64. The installer reports the official prerequisite when it is
missing and does not copy system DLLs.

## Verification

Download `SHA256SUMS` from the same release and verify the artifact before
installation:

```bash
sha256sum --check SHA256SUMS
```

## Feedback and issues

Open an issue in this repository with your operating system, hardware, and
the model you were using. That is also the support channel.

## License

Reflexor is proprietary software. Open-source dependencies remain under their
respective licenses and notices.
