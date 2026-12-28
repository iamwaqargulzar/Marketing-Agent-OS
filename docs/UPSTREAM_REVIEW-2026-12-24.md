# December 24 upstream and installation review

Marketing Agent OS 2.4.1 packages 244 skills, including all 19 aliases, and 25 agent briefs. The previous 2,546 installed files are still present by path. The new files are an advertising integration guide and a compatibility archive.

| Source | v2.4.0 | v2.4.1 | Entries | Changes |
|---|---|---|---:|---|
| A | `befb382d` | `092fdd69` | 961 | Three registry download badges changed. |
| B | `f599db7b` | `63e1a590` | 646 | Update SEO release metadata, documentation and installer references to 3.0.1. The scheduled cost helper already shipped in 2.4.0. |
| C | `989cae01` | `989cae01` | 71 | Same GEO, reporting and CRM source. |
| D | `913b9028` | `52e78c71` | 957 | Add AdPlug guidance and update advertising, cold email, follow-up cadence, prospecting, list suppression and campaign staging. |

The [source manifest](../SOURCE_MANIFEST.md) identifies the four repositories. Each default branch matched the corresponding pin. Paths, Git blob IDs and executable modes matched GitHub for all 2,635 current entries and 2,494 compatibility entries. The license files were unchanged.

## Behavior and compatibility

- The updated cold-email workflow defaults to two or three messages. Use `python3 scripts/library.py read marketing-v240 skills/cold-email/references/follow-up-sequences.md` from the installed `marketing-os` folder to review the previous three-to-five-message sequence. The two earlier compatibility archives are unchanged.
- The original AdPlug guide discloses sponsorship. The portable workflow treats it as an optional connector and requires approval of the exact preview before changing an account. List staging requires permission to store contact data.
- All three installed copies of the cost helper were tested on both sides of the December 21 change. One live Google Organic task with ten results defaults to an estimate of $0.004, consistent with the [provider rate table](https://dataforseo.com/pricing/serp/google-organic-serp-api). No paid query was made.

## Dependencies

The preserved SEO lock includes Soup Sieve 2.10 for Python versions below 3.11.5. Managed setup requires Python 3.11.5 or later. All three managed environments resolved Soup Sieve 4.1.6 and passed `pip check` on both tested interpreters. An isolated downgrade simulation changed the version metadata in a disposable environment. The launcher rejected the old version, and approved setup repaired it. The launcher ignores inherited Python search path overrides for these environments.

The [Pillow advisory](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9) identifies 13.1.0 as the fix. PyPI still listed 13.0.0 as the latest release. Current and earlier SEO resolved 13.0.0, and GEO resolved 12.3.0 under its upstream ceiling. No direct ImageMath use was found in the shipped Python sources. The installer and offline dependency check warn about affected versions. Preserve the alerts and retest when compatible fixes are available.

## Validation

- Two builds of the [standalone installer](../INSTALL.md) produced the same bytes. SHA-256 was `d13d8926937af48e2bb31fae46a059c193f931c9037edea3c461f8038c098cdc`.
- A clean installation with managed dependencies on Linux Python 3.14.10 matched the files of a v2.4.0 upgrade with Python 3.12.16. All prior aliases still resolve to the same targets. The installed GEO scorer analyzed a local fixture. All 71 marketing CLIs started without credentials or arguments.
- Agent Skills CLI 1.5.22 discovered all 244 skills. A selection installed for Codex, Claude Code, OpenCode, Pi, Amp and Cursor preserved the seven archives and selected references.
- Source A passed 1,143 tests. Source C passed 17. Source D passed 1,867 Node tests, 23 packaging tests and both validator regression scripts.
- Source B passed 6,230 tests locally, including live public GitHub sync dry runs, browser checks and PDF cases. The repeat run used a temporary Git checkout, Chromium and pypdf. It passed 6,229 tests. The home-directory check passed separately with the system account home, which the synthetic test home did not match. Five Windows PowerShell cases and one case-insensitive filesystem case skipped locally. All six passed in the [upstream Windows job at the same revision](https://github.com/AgriciDaniel/claude-seo/actions/runs/51574170066/job/159399933055). One browser cleanup timeout in an earlier run passed three isolated reruns and the full repeat run.
- All 37 package tests passed separately on Python 3.12 and 3.14, including PowerShell 7. The ZIP produced identical files in all 11 distinct project directories supported by the 14 named targets. The Linux CI definition now exercises the ZIP with managed setup and offline dependency checks.

These results cover local Linux execution and file projections. The upstream Windows results apply only to source B. The integrated build still needs hosted macOS and Windows validation. Provider credentials, live ads, mail delivery, paid API calls and native execution in each host were outside the test scope.

Run `python3 scripts/build_installer.py` to reproduce the ZIP. For validation, follow [maintenance](MAINTENANCE.md) and [installation](../INSTALL.md). Use disposable copies with the upstream Git metadata and test dependencies when running source suites.
