## Tool Integrations

For implementation, see the [tools registry](shared/tools-REGISTRY.md). Key advertising platforms:

| Platform | Fits | MCP | Guide |
|----------|----------|:---:|-------|
| **Google Ads** | Search intent, high-intent traffic | ✓ | [google-ads.md](shared/tools-integrations-google-ads.md) |
| **Meta Ads** | Demand gen, visual products, B2C | ✓ (official, start read-only) | [meta-ads.md](shared/tools-integrations-meta-ads.md) |
| **LinkedIn Ads** | B2B, job title targeting | - | [linkedin-ads.md](shared/tools-integrations-linkedin-ads.md) |
| **TikTok Ads** | Younger demographics, video | - | [tiktok-ads.md](shared/tools-integrations-tiktok-ads.md) |

For tracking setup, see the **conversion-tracking** skill; tool guides: [ga4.md](shared/tools-integrations-ga4.md), [segment.md](shared/tools-integrations-segment.md)

To read several ad accounts through one connection instead of one API per platform, the options include reporting connectors ([Supermetrics](shared/tools-integrations-supermetrics.md), [Coupler](shared/tools-integrations-coupler.md)), MCP gateways ([Composio](shared/tools-integrations-composio.md), [Cogny](shared/tools-integrations-cogny.md)), [AdPlug](shared/tools-integrations-adplug.md), a hosted MCP server for Google, Meta, LinkedIn, Microsoft and Reddit Ads when the agent should also make approved changes, and Magister, which puts ad accounts, GA4, and Search Console behind one MCP server and creates campaigns paused.

---

## Related Skills

- **ad-creative**: For generating and iterating ad headlines, descriptions, and creative at scale
- **revops**: For the CRM side of ABM — lead scoring, routing, and the offline conversion loop
- **customer-research / competitor-profiling / positioning**: Voice-of-customer that feeds ad copy and angles; and turning an organic-teardown shortlist + the personas doc from [creative-research-automation.md](creative-research-automation.md) into full competitor dossiers and positioning
- **copywriting**: For landing page copy that converts ad traffic
- **conversion-tracking**: For pixel and conversion tag installation, CAPI and server-side delivery, and tracking audits. Launching without conversion tracking is the first strategy mistake above
- **analytics / attribution**: The blended-CAC inputs behind [payback-period.md](payback-period.md); **pricing** sets the ARPU + plan structure that drive its Payback math (why blended LTV:CAC hides $9-vs-$999 variance)
- **ab-testing / cro**: For landing page tests and post-click conversion rates that improve ROAS
