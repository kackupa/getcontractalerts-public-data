# Federal opportunity catalogue by industry: 29 November 2026

Our saved catalogue contained **3,296 active SAM.gov records with future response deadlines** when observed on **29 November 2026 at 22:13:40 UTC**. Manufacturing accounts for 1,901 records, construction 427, and professional, scientific and technical services 296.

Published by [Get Contract Alerts](https://getcontractalerts.com/). Use this dated industry breakdown to choose a broad NAICS search, then narrow it to the service and places where your business works.

**[Read the research report on Get Contract Alerts](https://getcontractalerts.com/insights/sam-industry-catalogue-2026-11-29).** This repository retains the source data, counting method and verification instructions below.

## Industry breakdown

The three multi-prefix NAICS sectors are combined: manufacturing **31–33**, retail trade **44–45**, and transportation and warehousing **48–49**. Sector names follow the [US Census NAICS structure](https://www.census.gov/programs-surveys/economic-census/year/2022/guidance/understanding-naics.html).

| NAICS sector | Industry | Catalogue records |
| --- | --- | ---: |
| 31-33 | Manufacturing | 1,901 |
| 23 | Construction | 427 |
| 54 | Professional, Scientific, and Technical Services | 296 |
| 56 | Administrative and Support and Waste Management and Remediation Services | 197 |
| 81 | Other Services (except Public Administration) | 107 |
| 53 | Real Estate and Rental and Leasing | 72 |
| 48-49 | Transportation and Warehousing | 58 |
| 51 | Information | 50 |
| 62 | Health Care and Social Assistance | 50 |
| 61 | Educational Services | 27 |
| 11 | Agriculture, Forestry, Fishing and Hunting | 22 |
| 72 | Accommodation and Food Services | 22 |
| 42 | Wholesale Trade | 21 |
| 71 | Arts, Entertainment, and Recreation | 12 |
| 22 | Utilities | 11 |
| 52 | Finance and Insurance | 10 |
| 92 | Public Administration | 6 |
| 21 | Mining, Quarrying, and Oil and Gas Extraction | 4 |
| 44-45 | Retail Trade | 3 |

**Total: 3,296 records across 19 sectors with records.** The original query returned 23 individual two-digit prefixes. Manufacturing combines 129 records under 31, 99 under 32 and 1,673 under 33. Retail combines 2 under 44 and 1 under 45; transportation and warehousing combines 43 under 48 and 15 under 49.

## Turn an industry code into a useful search

1. Open the [federal NAICS search](https://getcontractalerts.com/us/naics-contract-alerts). Enter a two-digit prefix for a broad group or a six-digit code for a specific industry.
2. Add a state where your team can deliver. Read the work location and scope in each official notice.
3. Use the buyer's language to refine your search. For example, start janitorial services with **561720**, plumbing and HVAC with **238220**, or electrical work with **238210**. The [federal search recipes](US-FEDERAL-SEARCH-RECIPES.md) give service terms and scope checks.
4. Record the official URL, latest amendment, response deadline, review owner and next action. Copy the [team review card](US-FEDERAL-TEAM-TRIAGE.md) into your working notes or Slack thread.

For manufacturing, run the [31](https://getcontractalerts.com/us/naics-contract-alerts?naics=31), [32](https://getcontractalerts.com/us/naics-contract-alerts?naics=32) and [33](https://getcontractalerts.com/us/naics-contract-alerts?naics=33) searches separately. The search accepts digits; a sector range such as `31-33` represents several prefixes.

## Capture, source and counting method

- **Observation:** 2026-11-29T22:13:40.234382+00:00, recorded with a read-only catalogue query.
- **Last successful SAM import checkpoint:** 2026-11-28T12:40:23.768316+00:00. A subsequent source-health read reported no fetch error and an available source. The checkpoint and observation are separate timestamps; this is a dated catalogue snapshot.
- **Source:** the official [SAM.gov daily public Contract Opportunities extract](https://sam.gov/data-services/Contract%20Opportunities/daily). The importer uses its `privacy=Public` CSV download.
- **Selection:** stored `source='sam'`, stored `status='active'`, and a future or absent response deadline. All 3,296 selected records had a stated future deadline; the absent-deadline count was zero.
- **Geography:** the query includes all stored places of performance. It applies no country or state filter.
- **Grouping:** first two characters of each stored NAICS code, then the three Census multi-prefix sectors are combined. Each returned prefix contributes to exactly one sector.
- **Unit:** stored notice records. Counts describe the imported catalogue, rather than complete market coverage, unique contracts, awards, spending, keyword demand or a trend over time.

The linked public NAICS search uses domestic US work and requires more than three days to respond. Its displayed totals therefore use a different selection from this snapshot. Review the current notice on [SAM.gov](https://sam.gov/opportunities) for the latest documents and deadlines.

## Download, verify and cite

- [Original grouped query receipt and SQL](sam-industry-snapshots/20261129T221340Z/query-receipt.json).
- [Combined sector counts and search URLs](sam-industry-snapshots/20261129T221340Z/sector-summary.json).
- [Public source, import checkpoint and source-health provenance](sam-industry-snapshots/20261129T221340Z/source-provenance.json).

Run `python verify_sam_industry.py` to recompute sector totals from the saved receipt and verify UTC dates, field allowlists, prefix uniqueness, the 3,296-record total, zero unknown deadlines, and JSON/table agreement. The verifier makes no network or database requests. Run `python verify.py` to verify publication checksums. Rerunning the recorded SQL against a later catalogue would capture a different population because its deadline test uses the execution time.

Suggested citation: **Get Contract Alerts, Federal opportunity catalogue by industry, observed 29 November 2026 at 22:13:40 UTC**, with a link to this dated page and its receipt. Our original aggregation and explanation use the repository's [licence and attribution terms](LICENSE.md). The source is the public SAM.gov extract; [SAM.gov's terms](https://sam.gov/about/terms-of-use) identify its public data access and sharing rules. This publication contains aggregate counts and methodology, with no notice text or contact details.

## Receive matches for your business

[Start US federal contract alerts](https://getcontractalerts.com/tender-alerts/us-federal?utm_source=github&utm_medium=owned_resource&utm_campaign=seo_slack_20261129&utm_content=sam_industry_snapshot#signup) with your website or business description. Get new business matches by email and in your connected Slack channel Monday to Friday. Start with 7 days free, then US$5/month. No card needed to start.
