# Reflexor CLI Releases

This repository publishes the official native Reflexor CLI installers. The
CLI is proprietary and does not require Node.js or npm after installation.

## Available platforms

All six targets are published. Windows ARM64, Linux ARM64 and macOS Intel are available builds; tested support is not promised for every target.

- Windows 10/11 x64 — `reflexor-cli-windows-x64-setup.exe`
- Windows 10/11 ARM64 — `reflexor-cli-windows-arm64-setup.exe`
- Ubuntu/Debian Linux x64 — `reflexor-cli-linux-x64.deb`
- Other Linux x64 — `reflexor-cli-linux-x64.tar.gz`
- macOS Apple Silicon — `reflexor-cli-darwin-arm64.tar.gz`
- macOS Intel — `reflexor-cli-darwin-x64.tar.gz`
- Ubuntu/Debian Linux ARM64 — `reflexor-cli-linux-arm64.deb`
- Other Linux ARM64 — `reflexor-cli-linux-arm64.tar.gz`

Each release also has portable Windows archives with no installer:
`reflexor-cli-windows-x64.zip` and `reflexor-cli-windows-arm64.zip`.

## Downloads

The Windows installers are not signed yet, so Windows will warn you the first time you open one: choose More info, then Run anyway. If macOS blocks the CLI, go to System Settings, Privacy & Security, and choose Open Anyway.

Use the latest release for your platform:

- [Windows x64 setup](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-windows-x64-setup.exe)
- [Windows ARM64 setup](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-windows-arm64-setup.exe)
- [Ubuntu/Debian Linux x64](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-linux-x64.deb)
- [Other Linux x64 archive](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-linux-x64.tar.gz)
- [macOS Apple Silicon archive](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-darwin-arm64.tar.gz)
- [macOS Intel archive](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-darwin-x64.tar.gz)
- [Ubuntu/Debian Linux ARM64](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-linux-arm64.deb)
- [Other Linux ARM64 archive](https://github.com/Reflexor-app/cli-releases/releases/latest/download/reflexor-cli-linux-arm64.tar.gz)

Every release also includes `SHA256SUMS` and `release-manifest.json`.

## macOS installation

In Terminal, go to the folder with the download and run the commands below. On
an Intel Mac, use `reflexor-cli-darwin-x64.tar.gz`. They install to the same
place the older `.pkg` used, so they also update that install.

```bash
sudo mkdir -p /usr/local/lib/reflexor-cli /usr/local/bin
sudo tar -xzof reflexor-cli-darwin-arm64.tar.gz -C /usr/local/lib/reflexor-cli
sudo ln -sf ../lib/reflexor-cli/reflexor /usr/local/bin/reflexor
```

## Linux archive installation

Extract the archive and place the bundle in a user-owned directory:

```bash
mkdir -p "$HOME/.local/reflexor-cli" "$HOME/.local/bin"
tar -xzf reflexor-cli-linux-x64.tar.gz -C "$HOME/.local/reflexor-cli"
ln -sf "$HOME/.local/reflexor-cli/reflexor" "$HOME/.local/bin/reflexor"
```

Add `$HOME/.local/bin` to `PATH` if it is not already present.

On Ubuntu or Debian you can install the `.deb` instead:

```bash
sudo apt install ./reflexor-cli-linux-x64.deb
```

## First use

The CLI needs a model before it can answer anything. On first use it offers
to download a small catalog model (about 468 MB for the smallest one) and
waits for your confirmation. If you already run Ollama, it can use that
instead. Nothing is downloaded without your confirmation.

```bash
reflexor doctor   # check the backend, the model and your workspace
reflexor          # start an interactive session in the current directory
reflexor chat "explain this error"   # one question, no tools
```

Run `reflexor --help` for the full command list.

## Windows prerequisite

The Windows installer requires the Microsoft Visual C++ 2015–2022
Redistributable x64. The installer reports the official prerequisite when it is
missing and does not copy system DLLs.

## Verification

Download `SHA256SUMS` from the same release. It lists every artifact, so
check only the file you downloaded:

```bash
# Linux
grep reflexor-cli-linux-x64.tar.gz SHA256SUMS | sha256sum --check -
# macOS
grep reflexor-cli-darwin-arm64.tar.gz SHA256SUMS | shasum -a 256 --check -
# Windows PowerShell
Get-FileHash .\reflexor-cli-windows-x64-setup.exe -Algorithm SHA256
```

On Windows, compare the printed hash with the matching line in
`SHA256SUMS` yourself.

## Feedback and issues

Open an issue in this repository with your operating system, hardware, and
the model you were using. That is also the support channel.

## License

Reflexor is proprietary software. Open-source dependencies remain under their
respective licenses and notices.
