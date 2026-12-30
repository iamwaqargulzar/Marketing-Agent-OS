# Marketing Agent OS installation

## Single installation

From the directory containing the release ZIP, run the command below with Python 3.12. Use a new project directory or a project with no conflicting skills.

```sh
python3 Marketing-Agent-OS-v2.4.2.zip --project /path/to/project --with-runtime-deps
```

On Windows, substitute `py -3.12` for `python3`. From a checkout, substitute `scripts/install.py` for the ZIP. The shell wrappers accept `--with-runtime-deps` or `-WithRuntimeDeps` on PowerShell. The ZIP runs directly without unpacking it yourself.

This installs all 244 skills, 25 agent briefs, four current source archives and four compatibility archives. The optional dependency flag downloads Python packages into three isolated environments for current SEO, GEO and legacy SEO. The launcher picks the right environment. The default is under the user's home directory in `.local/share/marketing-agent-os`. To relocate it, set the same absolute `MAOS_ENV_HOME` for installation and execution. Omit the flag for an offline install.

Use Node.js 22 or later for the full JavaScript tool set. Browser automation, platform-specific plugins, provider access and some report formats may need extra system software, logins or host registration. Installation does not enable hooks or contact any marketing accounts.

From the destination project, verify the installation and look up commands.

```sh
python3 .agents/skills/marketing-os/scripts/library.py verify
python3 .agents/skills/marketing-os/scripts/library.py list source-d --tools --find tools/clis/
```

The default installer skips existing skill directories. Before upgrading an older installation, review local edits and back them up. Use `--dry-run` to preview changes and `--force` only when replacing the selected directories is intended.

For a managed upgrade from v2.4.0 or v2.4.1, use the same Python version and environment location as before. After backing up local changes, run the following from the project directory with the ZIP in that directory.

```sh
python3 Marketing-Agent-OS-v2.4.2.zip --project . --force --with-runtime-deps
python3 .agents/skills/marketing-os/scripts/library.py verify --dependencies
```

Managed dependencies require Python 3.11.5 or later. Setup checks new and existing environments and repairs Soup Sieve versions below 4.0. Reusing a managed environment also checks for newer Pillow and Soup Sieve packages within its dependency constraints. Verification checks installed packages offline. It warns about Pillow releases before 13.1.0. Until a compatible fix is available, avoid ImageMath division and modulo on untrusted images. The archived upstream lockfile is for source reproduction. Use the managed installer for execution.

## Operating systems

- Linux and macOS: `./install.sh --agent universal --scope project --project /path/to/project`
- Windows PowerShell: `.\install.ps1 -Agent universal -Scope project -Project C:\path\to\project`
- Python 3 fallback on any OS: `python3 scripts/install.py ...` (Windows may use `py -3 scripts/install.py ...`)

## Codex

Project: `python3 scripts/install.py --agent codex --scope project --project /path/to/repo`

User: `python3 scripts/install.py --agent codex --scope user`

The installer targets `.agents/skills/` for project installs and `~/.agents/skills/` for user installs.

## Claude Code

Project: `python3 scripts/install.py --agent claude-code --scope project --project /path/to/repo`

User: `python3 scripts/install.py --agent claude-code --scope user`

Or add this repository as a local Claude plugin marketplace and install `marketing-agent-os@marketing-agent-os`.

## OpenCode

Project: `python3 scripts/install.py --agent opencode --scope project --project /path/to/repo`

User: `python3 scripts/install.py --agent opencode --scope user`

OpenCode can also read universal `.agents/skills/`, so a Codex/universal install can be shared.

## Selective installs

Use repeated `--skill` flags, for example:

`python3 scripts/install.py --agent codex --skill marketing-os --skill seo --skill ai-seo --skill cro`

With 244 skills, a selective install improves discovery on hosts with limited context budgets. Skills mention related skills by name; if one is not installed, the agent says so instead of failing.

The Python installer includes the shared `marketing-os` library with specialist selections. When selecting specialists through a third-party skill manager, select `marketing-os` too. The launcher reads and runs original tools on demand. See the [source library guide](skills/marketing-os/references/source-library.md). Use `--force` to upgrade an existing package-owned skill after reviewing local changes.

## Additional hosts

The installer also has native targets for Pi, Cursor, Gemini CLI, GitHub Copilot, Amp, Cline, Roo, Windsurf, OpenClaw, and Hermes. Run `python3 scripts/install.py --help` for the accepted `--agent` values. The `universal` target is preferred whenever a host reads `.agents/skills`.

Directory support and native-discovery confidence differ by host. Consult `docs/COMPATIBILITY.md`; an installer target means Marketing Agent OS can project files into that host's documented or conventional directory, not that every host version has been executed in CI.

## Verification

Run `python3 scripts/doctor.py` against the supplied release manifest before installation. Use `--dry-run` to preview targets.
