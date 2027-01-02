# Postmortems.app Publisher Rights Assessment

> **Status:** Preliminary research; not legal advice or legal clearance.
> **Research batch:** 1 of 13 planned publisher batches.
> **Evidence checked:** 2027-01-02.
> **Records covered:** 88 of 242 records across the ten highest-frequency hosts.
> **Decision effect:** None. The rights register remains `not_assessed` and
> `blocked_pending_source_level_review` for every record.

## Scope and method

This batch examines current official publisher terms and policies for the ten
most frequent hosts in
[`postmortems-rights-register-b784a45.csv`](../../reports/postmortems-rights-register-b784a45.csv).
The domain counts total 88 records. The CSV retains the per-record UUID,
original URL, archive URL, and source-record blob identity; this report does
not replace that mapping.

Current terms do not establish which terms applied when older pages were
published. Nor do a publisher's general terms establish who owns each specific
post, whether an employee or customer supplied it, or whether the post has an
individual license. Consequently, these are screening signals, not per-page
permission determinations. The classifications below concern proposed
ReliabilityGraph source-content use, not the earlier transport-only `HEAD` or
bounded `GET` checks.

No source-page body was fetched or stored for this research batch. Web search
returned short snippets for some results; they were not treated as content
review and were not copied into the report. No content-level relevance ratings
were assigned; all 88 records remain `unverifiable` pending authorized,
page-level review.

## Publisher findings

| Host | Records | Publisher / evidence checked 2027-01-02 | Automated retrieval | Processing | Local storage | Public redistribution | Confidence and unresolved applicability |
|---|---:|---|---|---|---|---|---|
| `aws.amazon.com` | 18 | Amazon Web Services. [AWS Site Terms](https://aws.amazon.com/terms/), updated 2025-06-04, “Copyright” and “License and Site Access.” The site terms reserve content rights, limit site use, and exclude data mining, robots, and similar extraction tools. | **restricted** | **restricted** | **restricted** | **restricted** | Medium for the current site-use restriction; low for historical page-level ownership and old terms versions. The individual `/message/` pages and any separately licensed materials still need review. The terms permit use only within their stated limited scope, not the proposed collection workflow. |
| `github.blog` | 16 | GitHub, Inc. The [GitHub Terms of Service](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service), effective 2026-04-27, §A.13 defines its Website around `github.com` and its subdomains, while `github.blog` is a separate domain. §D covers licenses for “Your Content” posted on the Service; it is not a blanket license to GitHub-authored blog posts. A 2020 [GitHub Blog policy update](https://github.blog/news-insights/policy-news-and-insights/updates-to-our-terms-of-service-and-our-privacy-statement/) says site-policy repository documents are CC0; it does not extend that license to blog articles. | **unclear** | **unclear** | **unclear** | **unclear** | Low. No blog-wide article reuse license or applicable separate terms were established. Each article's rights notice, author, publication date, and any third-party embeds require inspection. |
| `status.cloud.google.com` | 14 | Google LLC. [Google Cloud Terms](https://cloud.google.com/terms) are an agreement for a Customer's access to and use of Google Cloud Services. The [Cloud Service Health page](https://status.cloud.google.com/) describes the status dashboard, but no content reuse license for incident entries was located. | **unclear** | **unclear** | **unclear** | **unclear** | Low. The Cloud customer agreement does not on its face resolve reuse of public status-page incident reports. Need applicable Google website terms, publication-period evidence, and page-specific rights. |
| `blog.cloudflare.com` | 12 | Cloudflare, Inc. The [Website and Online Services Terms](https://www.cloudflare.com/policies/terms/), effective 2025-08-01, §§1, 6, and 8 cover Cloudflare-operated sites that link to the terms, reserve rights in site “Materials,” and condition AI-related bot collection on the stated robots/user-agent criteria. The current [robots.txt](https://www.cloudflare.com/robots.txt) lists named AI agents and a wildcard rule; it does not name ReliabilityGraph's audit user agent. | **unclear** | **unclear** | **unclear** | **restricted** | Medium for the conditional current bot restriction and reserved-rights notice; low for whether each blog page links to these terms, whether the wildcard meets the bot exception, and publication-era terms. Processing/storage need page-level rights review. Do not treat robots.txt alone as a license. |
| `incident.io` | 5 | incident.io Ltd. [Terms and Conditions](https://incident.io/legal/terms), effective 2026-08-01, govern Customer use of Services under an Order Form and define Customer/User Content licenses in that service relationship. The terms do not establish reuse rights for incident.io's public blog articles. | **unclear** | **unclear** | **unclear** | **unclear** | Low. Service terms are not assumed to govern public blog content. Need page-specific terms, article authorship, publication dates, and any reuse notice. |
| `status.heroku.com` | 5 | Heroku is a Salesforce product; the [Heroku agreements page](https://www.heroku.com/policy/) lists product/customer agreements. The [Heroku Status site](https://status.heroku.com/) identifies itself as an incident-history/status service; its current legal/footer terms were not captured in this batch. Salesforce's [Intellectual Property guidance](https://www.salesforce.com/company/legal/intellectual-property/) addresses Salesforce-owned content, but its application to each Heroku status post is not established here. | **unclear** | **unclear** | **unclear** | **unclear** | Low. Confirm the status site's governing terms, status-page operator, posting author, page-specific notices, and historical terms before classifying. |
| `discuss.circleci.com` | 5 | CircleCI, Inc. [CircleCI Discuss Terms of Service](https://discuss.circleci.com/tos), §§2–3, state that “User contributions” are licensed CC BY-NC-SA 3.0 Unported and that contributors represent they have rights to post. The terms page gives no verified version history in the evidence reviewed. | **unclear** | **unclear** | **unclear** | **unclear** | Low. CC BY-NC-SA could permit qualifying user contributions subject to noncommercial, attribution, and share-alike conditions. Verify each post's author/account, whether it is a covered contribution, publication date, and whether ReliabilityGraph's use satisfies the license. Do not apply it to CircleCI-authored or embedded third-party material without that check. |
| `medium.com` | 5 | A Medium-hosted publication with individual authors/publishers. [Medium Terms of Service](https://help.medium.com/hc/en-us/articles/213481318-Medium-Terms-of-Service), effective 2020-09-01 (page updated 2026-11-11), “Your Account and Responsibilities” and “Rights and Ownership,” says users retain rights, asks users not to copy/download/share absent rights, and grants Medium a content license for Medium Services only. | **restricted** | **restricted** | **restricted** | **restricted** | Medium for the terms' stated platform boundary; low for any particular post's separate license. The five posts have distinct author/publication contexts. Seek page-level author permission or a license before non-platform copying or reuse. |
| `www.honeycomb.io` | 4 | Hound Technology, Inc. d/b/a Honeycomb. [Honeycomb Terms of Service](https://www.honeycomb.io/terms), effective 2025-05-22, defines the Service to include `honeycomb.io`; its “Use of the Service” section prohibits unauthorized means to access or extract data and restricts copying/distribution of the Service. It says User Generated Content remains owned by the submitting user. | **restricted** | **unclear** | **unclear** | **unclear** | Medium for the explicit extraction restriction; low for applying service restrictions to each corporate blog article or any user/third-party contribution. Verify article notices, authorship, and publication-era terms. |
| `stackstatus.net` | 4 | Search-indexed [Stack Overflow incident-history RSS](https://stackstatus.net/history.rss) identifies the feed as “Stack Overflow - Incident History.” The root page returned HTTP 403 to the research fetch; no official applicable reuse terms were located. | **unclear** | **unclear** | **unclear** | **unclear** | Low. The RSS branding supports a Stack Overflow association but does not establish the site's legal operator, ownership of each post, or a content license. Obtain official operator/terms evidence and inspect individual author/page notices. |

### Classification interpretation

- `restricted` records a specific current restriction relevant to the intended
  operation; it is not a legal opinion about every page or every possible
  exception.
- `unclear` means this batch did not establish applicable permission or a
  prohibition for that operation.
- No source in this batch is classified `permitted` or `excluded`.
- None of these publisher-level signals changes an existing record's
  rights decision. In particular, the CircleCI CC BY-NC-SA provision is
  conditional and has not been attributed to individual records.
- Access to a page, a successful HTTP response, or a historical transport
  result establishes neither content relevance nor permission.

### Preliminary source eligibility summary

These are screening counts for this batch, not final per-record decisions:

| Screening result | Publisher hosts | Mapped records |
|---|---:|---:|
| At least one `restricted` permission signal | 3 | 27 |
| Overall publisher signal `unclear` (one or more permissions unresolved) | 7 | 61 |
| `permitted` | 0 | 0 |
| `excluded` | 0 | 0 |

AWS and Medium have restricted signals across all four intended uses; Honeycomb
has a restricted automated-retrieval signal. Cloudflare has a restricted
redistribution signal and an unresolved conditional automated-bot rule, so it
is counted as unclear overall. Existing per-record eligibility remains blocked
for all 88.

## Content relevance and quality

No source-page bodies were reviewed in this batch. Therefore:

- 0/88 records received a `high`, `medium`, `low`, or `irrelevant` content
  quality rating.
- 88/88 remain `unverifiable` for source-level quality.
- The 242-row register's existing `source_type=unknown`,
  `relevance=unverifiable`, `content_review_status=not_inspected`, and
  `rights_decision=blocked_pending_source_level_review` values remain
  unchanged.
- Exact publication dates and page-level authorship/license notices were not
  collected for these 88 pages; each is an outstanding applicability check.

## Manual and legal review queue

- AWS: verify the current Site Terms' application to each `/message/` page,
  historical terms, ownership, and any separate content license.
- GitHub Blog and Google Cloud Status: locate applicable website/content
  terms, publication-period evidence, author/third-party ownership, and page
  notices.
- Cloudflare: verify whether each blog page links to the current terms, whether
  the wildcard `robots.txt` group satisfies the AI-bot condition, and whether
  the actual intended collection client qualifies for that exception.
- incident.io, Heroku Status, Honeycomb, and StackStatus: establish which
  entity controls each page, governing site terms, content authorship, and
  publication-specific rights.
- CircleCI Discuss: inspect each post's author/account and confirm whether it
  is a covered user contribution under CC BY-NC-SA 3.0; establish the relevant
  terms version and intended-use compliance.
- Medium: obtain page-specific author permissions or licenses; the Medium
  platform license does not itself grant ReliabilityGraph external use.
- All 88 records: after an authorized basis is established, inspect content
  for incident relevance, symptoms/impact, mechanism, cause certainty,
  corrective actions, attribution, and duplicate/derivative status. Until
  then, retain `unverifiable`.

## v1 corpus recommendation and roadmap alignment

The current [`docs/PLAN.md`](../PLAN.md) identifies Wikimedia Wikitech as the
approved initial corpus and describes first-party GitHub, Cloudflare, and
Google Cloud reports as a conditional expansion after the pilot and rights
review. This Postmortems.app collection is not the plan's approved v1 corpus.
For this batch, recommend **exclude these 88 records from v1**; retain them as
blocked candidates for a separately approved expansion only after the remaining
publishers and page-level exceptions are reviewed. This does not substitute for
the plan's Wikimedia rights and quality gates.

## Remaining work

The other 154 records span 120 publisher hosts outside this batch. They require
bounded publisher batches, authoritative terms evidence, publication-period
and page-specific applicability checks, and explicit handling of third-party
content. All 242 records still require authorized source-content inspection
before assigning content-quality ratings. No source is eligible for ingestion
or redistribution based on this batch.
