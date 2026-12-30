# Source Manifest and Reconstruction Notes

This package was designed after a capability-level audit of four public repositories:

- https://github.com/aaron-he-zhu/aaron-marketing-skills
- https://github.com/AgriciDaniel/claude-seo
- https://github.com/zubair-trabzada/geo-seo-claude
- https://github.com/coreyhaines31/marketingskills

## Audited revisions

The package was checked against these upstream revisions. The snapshot date reflects the latest completed reconciliation cycle.

| Repository | Commit |
|---|---|
| `aaron-marketing-skills` | `a36f7f577217242a13006a0bb39992746e65274f` |
| `claude-seo` | `63e1a5905c709e2149f0143d6c29b67892baa140` |
| `geo-seo-claude` | `989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c` |
| `marketingskills` | `47035bbd89c1b472dc54c011189d234d68e9c234` |

## Scope and structure

This repository ships both a clean normalized compatibility layer and complete snapshots of the four audited upstream commits:

- `skills/` and `agents/` are generated from the snapshots and `overlays/`. They and the related root resources form the installable Marketing Agent OS layer.
- `upstreams/source-a` through `upstreams/source-d` are unchanged tracked-file snapshots used for auditing, attribution, and future reconciliation.

`scripts/build_skills.py` generates `skills/` from these snapshots plus `overlays/`, and the updater never changes `skills/` itself. This separation prevents duplicate skill discovery, preserves local additions, and makes source changes reviewable. `upstreams.lock.json` records the exact commit, repository, entry count, license, and platform-normalized tree hash for every snapshot.

| Catalog ID | Repository |
|---|---|
| `source-a` | `aaron-marketing-skills` |
| `source-b` | `claude-seo` |
| `source-c` | `geo-seo-claude` |
| `source-d` | `marketingskills` |

See `docs/MAINTENANCE.md` for the update workflow, `docs/UPSTREAM_REVIEW-2026-12-30.md` for the latest review decisions, and `UPSTREAM_STATUS.json` for the inventory reconciliation.

The compatibility sources `seo-v2` and `marketing-v2` preserve the earlier B and D trees. `marketing-v240` preserves D as shipped in v2.4.0, including the original outbound workflows. The `marketing-v241` archive retains the previous CLI behavior and references from v2.4.1. See [their immutable pins](overlays/_compat/pins.json) and the corresponding original notices in each archive.
