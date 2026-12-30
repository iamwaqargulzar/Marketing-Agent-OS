# December 30 upstream and installation review

Marketing Agent OS 2.4.2 includes 244 skills, 19 aliases within that count, 25 agent briefs and 71 provider CLIs. The [installer](../INSTALL.md) delivers four current libraries and four compatibility archives. All v2.4.1 skill names and alias targets are unchanged.

| Source | v2.4.1 pin | v2.4.2 pin | Tracked entries | Review |
|---|---|---|---:|---|
| A | `092fdd69` | `a36f7f57` | 961 | Refresh three download counters. |
| B | `63e1a590` | `63e1a590` | 646 | SEO remains at 3.0.1. |
| C | `989cae01` | `989cae01` | 71 | GEO, reporting and CRM are unchanged. |
| D | `52e78c71` | `47035bbd` | 964 | Adopt [2.14.66](https://github.com/coreyhaines31/marketingskills/releases/tag/v2.14.66), including eight skill changes and five CLI updates. |

All four default branches matched the [pins](../SOURCE_MANIFEST.md) on December 30. All 2,642 current and 3,451 compatibility entries matched their GitHub trees by path, Git blob ID and file mode. No licenses changed.

## Workflow changes

- Analytics covers four consent signals and handling of custom tags. The schema example now includes shipping and return terms. The teardown helper distinguishes an unreadable sitemap from a site with no discovered pages.
- Attribution adds a small-budget pause test. Churn prevention adds retention calculations using a consistent starting cohort. Revenue operations adds lead response and fair routing checks. Cold email treats replies and webhook data as untrusted. Prospecting clarifies when a role address is eligible.
- Meta Ads defaults to [v26.0](https://developers.facebook.com/docs/graph-api/changelog/version26.0/) with a version override. Tests cover paused campaigns and explicit ad set budget sharing. Search Console supports [device grouping and filters](https://developers.google.com/webmaster-tools/v1/searchanalytics/query), tokenless previews and error reporting.
- Paddle rejects incomplete price updates. Semrush reports local validation failures through the exit status. SearchApi drops embedded images but retains image links. The prior marketing archive is available as `marketing-v241` to reproduce earlier output. Earlier platform endpoints can expire independently of this package.

## Dependency checks

All four GitHub alerts refer to the preserved SEO lockfile. Its legacy Soup Sieve branch targets Python below 3.11.5. Managed setup requires at least Python 3.11.5 and Soup Sieve 4.0. Existing environments now check for compatible upgrades to both Soup Sieve and Pillow. All three environments installed Soup Sieve 4.1.6 and passed `pip check` on Python 3.12 and 3.14. A simulated downgrade in a temporary environment blocked launch. Repeating setup repaired the version and verification passed.

The [Pillow advisory](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9) lists 13.1.0 as fixed. PyPI still listed 13.0.0 as the latest release. SEO and retained SEO resolved 13.0.0, while GEO requires a version below 13 and resolved 12.3.0. No direct ImageMath references were found in the archived Python files. A regression test flags future references in the managed source trees. Indirect use by dependencies remains possible. See [security guidance](../SECURITY.md). No alerts were dismissed.

## Installation and validation

- Two Python 3.14 builds produced a byte-identical ZIP with SHA-256 `e727fec27c753d3276a6fb3a408162fbdcf15932166554da5881daf16d94197d`. The Python 3.12 ZIP used different compression. All 2,566 entries had identical contents and permissions across both builds.
- A clean install with Python 3.14.10 and an upgrade from v2.4.1 with Python 3.12.16 produced identical files. Both used `--with-runtime-deps`. All 2,548 previous installed paths remain, with five additions. The v2.4.1 marketing archive and the three older compatibility archives matched the prior package byte for byte.
- The ZIP produced the same 2,553 installed files in the 11 distinct project directories for 14 named installer targets. Agent Skills CLI 1.5.22 discovered 244 skills. A selection installed for Codex, Claude Code, OpenCode, Pi, Amp and Cursor retained all eight archives and the selected references.
- All 71 provider CLIs printed startup information without arguments or credentials. Provider tests used synthetic values, dry runs and mocked responses. No live ad operations, email delivery or paid API calls were made.
- A passed 1,143 tests. C passed 17. D passed 1,931 Node tests, 23 packaging tests and both validator regression scripts.
- B passed 6,230 local tests, including Chromium, PDF, PowerShell 7 and public GitHub sync dry runs. The isolated run passed 6,229 tests. The home-directory case passed separately using the system account home. Five Windows PowerShell cases and one case-insensitive filesystem case were skipped on Linux. All six passed in the [upstream Windows job for the pinned revision](https://github.com/AgriciDaniel/claude-seo/actions/runs/51574170066/job/159399933055).
- All 42 package tests passed independently on Linux with Python 3.12.16 and 3.14.10, including the PowerShell 7 wrapper and standalone ZIP comparison. The installed GEO scorer processed a local HTML fixture after dependency repair.

The results above cover local package execution and file installation. Hosted Windows and macOS validation of the integrated v2.4.2 build and native execution inside every host remain unverified. See [maintenance](MAINTENANCE.md) for reproduction steps.
