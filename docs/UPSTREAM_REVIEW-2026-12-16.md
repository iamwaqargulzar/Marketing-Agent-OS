# December 16 upstream and installation review

| Source | Previous | Current | Entries | Review |
|---|---|---|---:|---|
| A | `de11d29e` | `befb382d` | 961 | Three download badge files changed. The command guides, registry runtime and dashboards remain available. |
| B | `b209a097` | `f599db7b` | 646 | Adopt the new publishing workflow, audit fixes, image detection, SERP overlap, product matrices and cost calculations. |
| C | `989cae01` | `989cae01` | 71 | Unchanged. Expose its GEO analysis, CRM and web dashboard through the installed library. |
| D | `7f27586a` | `913b9028` | 955 | Update 35 skill entrypoints, integration guides, scripts, provider clients and examples. Bundle both new Node helpers. |

All four heads matched their lock entries on December 16. Root licenses were unchanged. The [installed library](../skills/marketing-os/references/source-library.md) explains access and permissions. A full install provides 244 names, including 19 previous aliases, and 25 agent briefs. Two complete compatibility archives preserve the prior SEO and marketing revisions. Use the previous SEO runtime for the retired provider clients and their original scoring logic. Current provider scoring and historical scoring are distinct.

## Validation and limits

- The test build and reconciliation check every current snapshot, all declared skill names, previous names, licensed outputs and the byte content of the archives. The standalone ZIP uses the same installer. The Agent Skills CLI 1.5.22 also discovered and copied all 244 skills in a temporary Codex project.
- Linux verification used Python 3.14, Node 24 and PowerShell 7. Source tests ran in temporary copies with synthetic fixtures. Checks requiring a Git checkout ran against temporary Git metadata. All 71 marketing CLIs opened offline without account credentials. The integration suite exercises registry status, dashboard generation, saved SERPs, product matrices, local crawler rules, conversion copy counts and provider command parsing.
- SEO and GEO require different Pillow versions. The optional environments resolved separately and passed `pip check`. The original SEO lock still contains a Soup Sieve 2.10 branch for Python below 3.11.5. Managed setup requires Python 3.11.5 or later and Soup Sieve 4 or later. The original upstream lock remains byte-exact.
- Chromium layout, form, browser proxy and PDF tests ran separately after adding their optional test dependencies. Five Windows PowerShell 5.1 cases and one case-insensitive filesystem case require a different platform. Two live GitHub sync checks were rate-limited. The existing cross-platform CI definition includes the new package tests. A hosted run, live provider operations, billing, publication, and every host's native agent execution are outside this local verification.

## Release checks

| Verification | Observed result |
|---|---|
| Package tests | All 34 passed separately on Linux with Python 3.12.16 and 3.14.10, including the PowerShell 7 wrapper. |
| Installer | Two ZIP builds were byte-identical. Direct ZIP installation with optional dependencies succeeded on both Python versions. All three environments passed dependency checks on each version. |
| Source integrity | All 2,633 installed entries matched GitHub's recursive trees at the exact four commits by path, Git blob ID and executable mode. |
| A | 1,135 tests passed in the initial source run. All tests from the two files needing Git metadata passed on rerun in a temporary repository. |
| B | 6,192 tests passed in the isolated main run. The three public example-domain checks passed separately. Browser, PDF and PowerShell 7 tests passed on targeted reruns. Eight environment-dependent checks remain unverified as described above. |
| C | All 17 source tests passed. The installed CRM rendered a synthetic prospect in a temporary home directory. |
| D | All 1,867 Node tests passed. Offline smoke checks exercised all 71 installed provider clients with no arguments. That verifies startup and usage output only. |

To reproduce the package checks, run `python3 -m unittest discover -s tests -v` after installing the helper test dependencies in the CI workflow. Run `python3 scripts/build_installer.py` to create the ZIP and print its SHA-256 digest. Run upstream tests in disposable source copies with isolated home directories, no provider credentials and networking disabled unless a specific test needs public data.
