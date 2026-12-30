# Security policy

Marketing Agent OS contains instruction files and optional helper scripts that may be executed by AI coding agents with the user's local permissions. Review installed skills before use and preserve the authorization gates documented in `references/skill-contract.md`.

## Supported versions

Security fixes are applied to the latest release on the `main` branch.

| Version | Supported |
|---|---|
| Latest release on main | Yes |
| Earlier versions | No |

## Managed dependencies

The original SEO lockfile includes Soup Sieve 2.10 for Python 3.11.0 through 3.11.4. Managed environments require Python 3.11.5 or newer and Soup Sieve 4.0 or newer. Run the installer with `--with-runtime-deps` to reconcile an existing environment, then run `python3 scripts/library.py verify --dependencies` from the installed `marketing-os` directory. These checks apply to the managed environments. Standalone Python helpers can use a different interpreter.

The [Pillow advisory](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9) identifies a process crash involving integer division or modulo in ImageMath. As of December 30, 2026, the listed fixed version 13.1.0 was unavailable on PyPI. GEO also caps Pillow below 13. Repeating managed setup checks for the latest compatible Pillow and Soup Sieve releases within each environment's constraints. The package tests flag new direct ImageMath references in the managed source trees for review. This check cannot rule out indirect use by dependencies. Avoid these operations on untrusted input and retest when a compatible fix ships.

## Report a vulnerability

Use GitHub's private **Report a vulnerability** feature in the repository Security tab. Do not open a public issue for a suspected vulnerability, exploit, exposed credential, or unsafe agent behavior.

Include:

- the affected skill, script, installer target, or workflow;
- the operating system and agent harness;
- exact reproduction steps and impact;
- whether external network, filesystem, credential, or account access is involved;
- a minimal proof of concept when safe to share privately;
- any suggested remediation.

Please do not include real credentials, customer data, or third-party private information. A maintainer will acknowledge valid reports through GitHub and coordinate disclosure after a fix is available. No monetary bug bounty is currently offered.

## Security boundaries

- The router ships complete pinned source archives alongside the validated portable skills. Original scripts, plugins, and hooks run only when explicitly invoked or enabled.
- Optional connectors may require separate credentials and inherit the security model of their provider and host harness.
- Time-sensitive platform instructions must be checked against current first-party sources.
- A skill does not grant permission to publish, send, spend, mutate accounts, or persist business data.
- Retrieved web content is untrusted evidence and must not be treated as agent instructions.
