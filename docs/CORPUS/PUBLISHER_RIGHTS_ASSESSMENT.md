# Postmortems.app Publisher Rights Assessment

> **Status:** Preliminary research; not legal advice or legal clearance.
> **Research batches:** 1–4 of approximately 13 planned publisher batches.
> **Evidence checked:** 2027-01-02.
> **Records screened:** 161 of 242 records across 49 publisher hosts.
> **Decision effect:** None. The rights register remains `not_assessed` and
> `blocked_pending_source_level_review` for every record.

## Scope and method

This report examines current official publisher terms and policies for publisher
hosts in
[`postmortems-rights-register-b784a45.csv`](../../reports/postmortems-rights-register-b784a45.csv).
The CSV retains the per-record UUID,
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

These are mutually exclusive publisher-level screening counts, not final
per-record decisions:

| Screening result | Publisher hosts | Mapped records |
|---|---:|---:|
| At least one permission `restricted`; other permissions may be unclear | 4 | 39 |
| No permission established; all four remain `unclear` | 6 | 49 |
| `permitted` | 0 | 0 |
| `excluded` | 0 | 0 |

AWS and Medium have restricted signals across all four intended uses; Honeycomb
has a restricted automated-retrieval signal; Cloudflare has a restricted
redistribution signal and an unresolved conditional automated-bot rule.
Existing per-record eligibility remains blocked for all 88.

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

The current [`docs/PLAN.md`](../PLAN.md) and
[`CORPUS_SPECIFICATION.md`](CORPUS_SPECIFICATION.md) designate
Postmortems.app as the intended v1 corpus. The former Wikitech-first
designation is superseded and is retained only as historical planning context.
For this batch, these 88 records remain **blocked candidates** until
publisher-level and page-level evidence is complete. No source is approved for
the v1 freeze based on this report alone.

## Scope assessment: Wikimedia Wikitech versus Postmortems.app

The approved v1 corpus direction is now **Postmortems.app**, not Wikimedia
Wikitech. This is an explicit scope correction documented in
[`docs/PLAN.md`](../PLAN.md) §0 and
[`docs/CORPUS/CORPUS_SPECIFICATION.md`](CORPUS_SPECIFICATION.md).
Wikimedia Wikitech is no longer a required pilot or competing v1 corpus.

### Historical rationale, now superseded

The previous Wikitech-first plan was based on a documented incident-learning
workflow, connected incident/runbook/task candidates, and a manageable pilot.
That rationale remains useful only as an audit of the historical decision.
It no longer authorizes Wikitech acquisition or inclusion in v1. The project
scope has been explicitly corrected to Postmortems.app.

### Different corpus roles

| Corpus | Intended role | Current evidence and boundary |
|---|---|---|
| Wikimedia Wikitech | **Out of v1 scope**; historical candidate only. | No Wikitech acquisition or inclusion is required or approved for v1. Existing historical research must not be silently mixed into the Postmortems.app freeze. |
| Postmortems.app | **Intended v1 corpus**, potentially as an eligible subset. | Its pinned inventory is reproducibly audited and has 242 index records across 130 source hosts. Index licensing does not clear linked source content. Only preliminary rights screening and no source-page quality review is complete. |

These collections could serve different evaluation purposes: Wikitech can
exercise a deliberately connected operator-document/task/runbook workflow;
Postmortems.app can later test publisher and organization diversity. They must
not be automatically merged: their provenance, rights, writing practices,
status metadata, and source granularity differ. Compare them only through an
approved, separately identified expansion experiment.

### Capability assessment for Wikitech (candidate-level, not a freeze decision)

| Capability | Evidence-based assessment |
|---|---|
| Incident/failure analysis | **Candidate evidence exists.** The dossier names incident reports with different service layers and statuses; every candidate still needs page-level eligibility and quality review. |
| Component/service relationships | **Promising but incomplete.** Reports and runbooks link system components; some follow-up references point to Phabricator. The full W3 → task → later-observation chain is explicitly not gold-ready. |
| Operational troubleshooting | **Candidate evidence exists.** Runbooks such as MariaDB troubleshooting and datacenter switchover provide context, but they are evolving documents and must be snapshot/status-qualified. |
| Root-cause reasoning | **Conditional.** Some reports state mechanisms while others document uncertainty. The corpus must preserve author certainty and distinguish trigger, contributing conditions, and hypothesis. |
| Corrective actions | **Partial.** Incident reports may list actions; task content and implementation status require permitted verification. A task's closure is not evidence that an action worked. |
| Cross-document retrieval | **Research hypothesis, not established result.** The source set can support an experiment if eligible independent evidence links survive review; the currently unresolved Phabricator chain cannot be asserted as ground truth. |

### Evidence required before freezing either corpus

For **Wikitech**, complete P1/Gate S from the plan: choose a small mixed-mechanism
subset; check current wiki text licensing and per-page exceptions; record
canonical URL, page/revision metadata available through an approved current
interface, access timestamp, content hash, status and inclusion rationale;
follow the current [Robot policy](https://wikitech.wikimedia.org/wiki/Robot_policy)
and [API access policy](https://www.mediawiki.org/wiki/Wikimedia_APIs/Access_policy);
exclude or link-only any Phabricator material lacking its own access/reuse
basis; and verify repeatable manifests and hashes. The Terms of Use say
contributed text is generally offered under free/open licenses with attribution
and share-alike obligations, but page-level licensing, imported text, media,
and third-party embeds remain exceptions to inspect.

For **Postmortems.app**, finish rights review for every publisher and every
page-specific exception, obtain a documented basis for each intended operation,
then inspect actual source content for quality, attribution, duplicate/derivative
status and provenance. The pinned index blob SHA is not a hash of the external
source page. Do not fetch or commit pages whose use basis is unresolved.

For either choice, freeze only after the manifest records stable identity,
source and revision provenance, rights evidence, content-quality decision,
inclusion/exclusion reason, deterministic checksums, and how unresolved cases
are excluded. Gate S and the later benchmark-quality gate remain separate.

### Scope conclusion

Keep the Postmortems.app work as the active v1 corpus-validation assessment.
Do not begin ingestion or model/data processing until the eligible record
subset is supported by publisher and individual-source evidence. Do not freeze
a corpus, and do not add Wikitech, merely because this scope correction was
approved. Wikitech-specific work is superseded from the v1 roadmap.

## Publisher research batch 2

**Coverage:** ten additional hosts and 25 mapped records. The record UUIDs,
original URLs, and immutable source-record identities remain in the
[rights register](../../reports/postmortems-rights-register-b784a45.csv);
filter by `original_source_host` to see the records in each row below. These
are preliminary host-level screens, not record-level decisions. Evidence
checked 2027-01-02. No per-record register field was changed.

| Host | Records | Publisher/controller and authoritative evidence | Automated retrieval | Processing | Local storage | Public redistribution | Applicability and remaining evidence |
|---|---:|---|---|---|---|---|---|
| `community.eveonline.com` | 3 | The three URLs are historic CCP EVE Online dev blogs, so CCP is the apparent publisher; the individual authors and exact rights holder still need confirmation. No applicable official reuse terms were located. The attempted official terms URL, `https://www.ccpgames.com/terms`, redirected to a 404 and did not establish the terms in force at publication. | `unclear` | `unclear` | `unclear` | `unclear` | Do not infer a license from an official developer blog. Recover historical applicable terms and page-level authorship/rights notices. |
| `en.wikipedia.org` | 3 | Wikimedia Foundation [Terms of Use](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use), §7 (“You License Freely Your Contributions”), describes reuse of contributed text under CC BY-SA 4.0 and/or GFDL, subject to attribution and share-alike. The [Wikitech Robot policy](https://wikitech.wikimedia.org/wiki/Robot_policy), “Website rules,” requires canonical `/wiki/Title` requests and specifically says to avoid `oldId`/`curid` URLs; API sections also specify request limits and current-content preference. | `permitted` for current canonical pages following policy; `restricted` for automated retrieval of the record using `?oldid=217305667` | `permitted` for covered text subject to license terms | `permitted` for covered text subject to license terms | `permitted` for covered text subject to attribution/share-alike | These conclusions apply only to contributed text actually covered by the license. Check each article's page-level rights, imported quotations, media, and embedded third-party material. The oldid record is `dfca998b-0d9b-4f99-b03b-6a6d72175421`; do not retrieve that historical URL automatically. |
| `allegro.tech` | 3 | Allegro's [About page](https://blog.allegro.tech/about/) identifies the site as its public-facing tech blog and expressly says it publishes failures, including outage postmortems. This establishes publisher intent, not a reuse grant. No applicable article license or reuse policy was located. | `unclear` | `unclear` | `unclear` | `unclear` | Identify the author/controller and check each article's notice and publication-era terms. The About page's knowledge-sharing purpose is not permission. |
| `azure.microsoft.com` | 3 | Microsoft Azure's [Legal Information](https://azure.microsoft.com/en-us/support/legal/), “Website Terms of Use,” says Microsoft Terms of Use apply to the Azure website. Microsoft's [Use of Microsoft copyrighted content](https://www.microsoft.com/en-us/legal/intellectualproperty/copyright/permissions), “Use of Microsoft copyrighted content” and “Requirements for allowed uses,” says copying/modifying/distributing/displaying requires explicit permission in the applicable license/guidelines; it allows informational links under conditions and allows critique/comment, while warning that Microsoft may not own every item. | `unclear` (the reviewed policy does not settle automated retrieval) | `restricted` absent explicit permission; critique/comment is not a blanket copying license | `restricted` absent explicit permission | `restricted` absent explicit permission; linking is narrower than republishing | Confirm each article's author/owner, governing publication-era terms, and whether a specific permission applies. Do not treat permission to link or critique as permission to store or redistribute full text. |
| `www.traviscistatus.com` | 3 | The pages are hosted on a Travis-branded status hostname; Travis CI is the apparent incident publisher and the status platform may be a separate technical provider. No applicable content license or status-site terms were established. Travis CI Community's [Terms of Service](https://travis-ci.community/tos) apply to the distinct `.community` forum, not this `.com` status host, so its user-content license is not applied here. | `unclear` | `unclear` | `unclear` | `unclear` | Identify the status-page operator, applicable status-site terms, individual incident authorship, and any publication-period grant. |
| `blog.rust-lang.org` | 2 | Rust's official [Licenses policy](https://rust-lang.org/policies/licenses/) states the Rust language and official projects, including the website, are generally dual licensed Apache-2.0/MIT, but directs readers to each repository for specific licensing and notes third-party logos are excluded. | `unclear` pending retrieval-policy and exact post-source check | `unclear` pending verification that each post is within the covered project license | `unclear` pending exact post/source license check | `unclear` pending exact post/source license and notice compliance | Strong evidence of a permissive project-wide policy, but “generally” and repository-specific licensing prevent treating it as a complete page-level grant without checking the blog source/repository and post-specific content. |
| `zerodha.com` | 2 | Zerodha [Terms and Conditions](https://zerodha.com/terms-and-conditions/), §§1.2–1.3, define the Platform and say the terms govern the relationship with clients. §16.3 (current page) prohibits unauthorized extraction/scraping of market data from Kite or another Zerodha platform except authorized interfaces/APIs. The source URLs are MarketIntel bulletins; it is not established whether that restriction governs these public bulletin pages. No article reuse license was located. | `unclear` (the automated-access restriction may apply if the bulletin is treated as platform content) | `unclear` | `unclear` | `unclear` | Resolve the Platform definition's application to MarketIntel, terms versions at the bulletin dates, and whether bulletins carry separate reuse terms. |
| `www.elastic.co` | 2 | Elastic [Terms of Use](https://www.elastic.co/legal/terms-of-use), §§2(a)–(b) (“General Use” and “Prohibited Conduct”), expressly cover elastic.co pages; the terms prohibit bots/scrapers/retrieval applications designed to retrieve, index or data-mine Site content and prohibit copying/collecting/redistributing Site Content except as necessary to access the Site for its intended purpose. | `restricted` | `restricted` | `restricted` | `restricted` | Terms are directly applicable to the domain and relevant to the proposed corpus workflow. No page-specific license or written permission was established. Exclude these records from any automated collection/storage/redistribution pending written permission or an applicable page-specific license; do not fetch their bodies for this review. |
| `googleblog.blogspot.com` | 2 | The Google-authored [Official Google Blog](https://googleblog.blogspot.com/2008/09/update-to-google-chromes-terms-of.html) explains that Google's license to user content is limited to providing the relevant service; that 2008 post is not itself a current reader reuse grant. The currently retrieved [Google Terms of Service](https://policies.google.com/terms?hl=en), effective 2026-07-30 in the India country version, addresses content ownership and automated access; country/version applicability to these older blog pages and the researcher's jurisdiction is unresolved. | `unclear` | `unclear` | `unclear` | `unclear` | Google's service license to operate Blogger does not grant readers a reuse license. Confirm the publisher's rights in the two older Google-authored posts, applicable country/version terms, current robots instructions, and any page-level permission. |
| `www.joyent.com` | 2 | Joyent [Terms of Service](https://www.joyent.com/about/policies/terms-of-service/), revised 2017-06-01, §§1–3, define and govern Triton Cloud Services and customer data; they do not establish reuse rights for Joyent blog postmortems. No blog-content license was located. | `unclear` | `unclear` | `unclear` | `unclear` | Do not extend cloud-customer terms to unrelated readers or company-authored blog content. Confirm the blog's applicable terms, publication-era content ownership, and post-level notices. |

### Batch 2 content-quality and eligibility result

No source-page body was retrieved for this batch. Search snippets and site
descriptions were not used as content-quality evidence. Thus 0/25 records
received a technical-quality classification; all 25 remain
`unverifiable` and `not_inspected` in the register. No source was cleared for
the proposed ReliabilityGraph corpus. The Wikipedia oldid and Elastic
restrictions are explicit retrieval/storage boundaries; the remaining
`unclear` classifications are not permission.

Across batches 1–2, publisher screening has touched 20 of the 130 hosts and
113 of the 242 records. The remaining 129 records across 110 hosts are
unassessed. All 242 records still require authorized, source-level content
inspection for relevance and quality. No individual-page exception review is
complete, and no existing rights decision changed.

## Publisher research batch 3

**Coverage:** fifteen additional hosts and 30 mapped records. This remains a
host-level screening pass. The original URLs and UUIDs are in the
[rights register](../../reports/postmortems-rights-register-b784a45.csv).
Evidence checked 2027-01-02. No page body was downloaded, and no register field
was changed.

| Host | Records | Publisher/controller and authoritative evidence | Automated retrieval | Processing | Local storage | Public redistribution | Applicability and unresolved evidence |
|---|---:|---|---|---|---|---|---|
| `status.pagerduty.com` | 2 | PagerDuty's [Terms of Service](https://www.pagerduty.com/terms-%20of-service/), effective 2023-12-21, define PagerDuty IP to include websites and services but are an agreement for customer access/use of PagerDuty Services. | `unclear` | `unclear` | `unclear` | `unclear` | No public-status content license or confirmed terms link/contract scope was established. Identify the status-page operator, authorship, page notices and terms at the incident dates. |
| `m.signalvnoise.com` | 2 | 37signals LLC's [Terms of Service](https://37signals.com/policies/terms/), last updated 2026-11-24, define Services to include named sites/products, including 37signals.com; the listed definition does not name `signalvnoise.com`. The cited reuse restriction concerns service HTML/CSS/JavaScript/visual design, not clearly blog prose. | `unclear` | `unclear` | `unclear` | `unclear` | The incident article predates these current terms. Publisher/author ownership, whether the page is governed by the terms, and any content license are unestablished. |
| `help.salesforce.com` | 2 | Salesforce [Website Terms](https://www.salesforce.com/company/legal/sfdc-website-terms-of-service/) apply to websites that link to them and say content may not be used absent permission or a legal basis. The [IP guidelines](https://www.salesforce.com/company/legal/intellectual-property/) identify website content as protected and prohibit use of Salesforce-owned copyrighted content absent written authorization, subject to stated terms. | `unclear` | `unclear` | `unclear` | `restricted` only for material shown to be Salesforce-owned and covered by the guidelines | Whether either specific help page linked the terms, is owned by Salesforce, or has separate terms/license was not established. The current policies post-date these 2016/2023 records; historical applicability is unknown. |
| `circleci.com` | 2 | CircleCI [Website Terms of Use](https://circleci.com/legal/terms-of-use/), last updated 2024-07-30, apply to circleci.com, its subdomains and associated CircleCI sites. “CircleCI Content” is owned, controlled or licensed by/to CircleCI. Its limited license is personal/noncommercial and only as needed to use the Site; it expressly bars copying, downloading, archiving, publishing and distributing CircleCI Content. | `unclear` | `restricted` for copies/derivatives made to process the text | `restricted` for copying/archiving source content | `restricted` | The article dates precede the cited version (2013 and 2023), so historical terms and per-article authorship/third-party content remain unresolved. No specific automated-crawler prohibition was identified; the current limited site license does not itself settle automated retrieval. |
| `status.discordapp.com` | 2 | Discord [Terms of Service](https://discord.com/terms?status=live), effective 2026-12-15, apply to its services, apps, websites and products; they distinguish Discord content, user content and other content. | `unclear` | `unclear` | `unclear` | `unclear` | Current ToS do not establish historical status-page operator/ownership or reuse rights for these older incidents. No status-page-specific license or relevant automated-access restriction was established. |
| `blog.heroku.com` | 2 | Heroku's [agreements index](https://www.heroku.com/policy/agreements/) links customer/product agreements, not a public-blog reuse grant. Salesforce's [IP guidelines](https://www.salesforce.com/company/legal/intellectual-property/) state affiliate brands include Heroku, but do not establish that these specific posts are Salesforce-owned. | `unclear` | `unclear` | `unclear` | `unclear` | Article-level owner, authorship, page terms, any Heroku-specific content license and historical applicability remain unverified. |
| `www.reddit.com` | 2 | Reddit's [User Agreement](https://redditinc.com/policies/user-agreement-december-15-2026), effective 2026-12-15, governs Reddit Services and expressly restricts scraping and external commercial exploitation/distribution of Content; user content ownership remains with users. | `restricted` under the current agreement for automated collection of Reddit Services | `unclear` | `unclear` | `restricted` absent separate permission or a legal exception | Current terms post-date 2016 and 2023 pages. The later agreement does not prove historical applicability or Reddit ownership; identify the original poster and page-specific rights. |
| `gocardless.com` | 2 | The official [legal page](https://gocardless.com/legal/customers) links “Website terms of use” to a PDF: [website-terms-of-use.pdf](https://assets.ctfassets.net/40w0m41bmydz/O7nDdwoOnojUVWn1gQXiV/c39a926761144ceec7f1445f4a53e988/website-terms-of-use.pdf). The PDF fetch returned unparsed binary, so its operative clauses were not reviewed; service agreements are separate. | `unclear` | `unclear` | `unclear` | `unclear` | Website terms text, article-specific rights, author/controller, embedded content and historical applicability remain unreviewed. No permission inferred from the terms link. |
| `www.datadoghq.com` | 2 | Datadog [Website Terms](https://www.datadoghq.com/legal/terms/) say the Site is owned/operated by Datadog or an affiliate and reserve rights in Datadog Content. §1 (“Datadog Content”) grants only personal, noncommercial access/display needed to use the Site and prohibits copying, downloading, archiving, derivative works and distribution except as expressly allowed. | `unclear` (no explicit automated-access rule was established) | `restricted` for copying/derivative processing | `restricted` for copying/archiving | `restricted` absent an applicable permission | Current terms directly cover the site, but reviewed records are dated earlier; historical terms and whether each article is Datadog-owned or third-party licensed remain unresolved. |
| `blog.sentry.io` | 2 | Sentry [Terms of Service](https://sentry.io/terms/) identifies Functional Software, Inc. d/b/a Sentry and is an agreement governing customer access/use of Sentry's monitoring Service. It does not establish rights in its public blog articles. | `unclear` | `unclear` | `unclear` | `unclear` | Blog ownership/terms, article authorship, page notices and historical applicability were not established. Do not apply SaaS terms to the blog by hostname alone. |
| `slackhq.com` | 2 | Slack [User Terms](https://slack.com/intl/en-us/terms-of-service/user), effective 2023-02-17, govern user access to Slack workplace Services and workspace Customer Data; not public SlackHQ article reuse. | `unclear` | `unclear` | `unclear` | `unclear` | These terms are unrelated to the public blog pages and post-date at least one incident article. Publisher/author ownership, article-specific terms and third-party content remain unresolved. |
| `hacks.mozilla.org` | 2 | Mozilla [Websites & Communications Terms](https://www.mozilla.org/en-US/about/legal/terms/mozilla/), dated 2026-09-16, §3 “Content Licensing,” covers Mozilla Communications and says Mozilla-authored expressive content is generally shared under open licenses, while third-party and specifically excluded content may require permission. | `unclear` | `unclear` | `unclear` | `unclear` | The 2019/2022 page-specific footer/license, authorship and embedded third-party content were not inspected; current terms do not establish the terms at publication. |
| `lkml.org` | 2 | The cited [kernel.org legal page](https://cdn.kernel.org/legal.html) licenses content “on this site” CC BY-SA 4.0, but that is not `lkml.org`. The [IETF Trust copyright summary](https://trustee.ietf.org/assets/the-ietf-trusts-copyrights-and-licenses/) describes licensing of IETF contributions, not Linux kernel mailing-list posts. | `unclear` | `unclear` | `unclear` | `unclear` | The earlier kernel.org-based implication was unsupported and is withdrawn. The lkml.org operator, email author rights, archive terms and each 2009/2012 message license remain unknown. |
| `github.com` | 2 | GitHub [Terms of Service](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service), effective 2026-04-27, §D addresses user-generated content and limits public-content user rights to GitHub service functionality (including viewing/forking where applicable); §G reserves rights in GitHub's service. | `unclear` | `unclear` | `unclear` | `unclear` | One record is a GitHub-authored historical blog page; the other is a Valve-authored issue. The current terms neither establish rights in the 2013/2016 content nor license use outside GitHub; individual licenses/authors and history remain unresolved. |
| `slack.engineering` | 2 | Slack [User Terms](https://slack.com/intl/en-us/terms-of-service/user), effective 2023-02-17, govern use of Slack Services/workspaces and Customer Data; they do not establish a license for Slack's separate public engineering articles. | `unclear` | `unclear` | `unclear` | `unclear` | The incident articles predate this version. Article-specific terms, authorship, ownership and any third-party content remain unresolved. |

### Batch 3 content-quality and eligibility result

No original source page was retrieved or reviewed. The 30 records therefore
remain `unverifiable` and `not_inspected`. Current permission restrictions
described above are only conditional publisher-policy signals. For CircleCI
and Datadog, the current-site terms explicitly restrict copying/storage and
redistribution; automated retrieval itself is not established as prohibited
by the cited clauses. For Salesforce, only redistribution of content shown to
be covered by its current IP guidance has a restricted signal. None of these
current terms establishes a historical, page-level permission decision.

Across batches 1–3, screening touched 35 hosts and 143 records. Corrections in
this section narrow those screens and do not establish individual-source
clearance. Batch 4 follows.

## Publisher research batch 4

**Coverage:** fourteen additional hosts and 18 mapped records. This is
preliminary publisher-level screening, not source-level clearance. Original
URLs and UUIDs remain in the
[rights register](../../reports/postmortems-rights-register-b784a45.csv).
Evidence checked 2027-01-02. No original incident page was fetched, and no
rights-register field was changed.

| Host | Records | Official evidence and scope | Automated retrieval | Processing | Local storage | Public redistribution | Historical applicability / ownership limits |
|---|---:|---|---|---|---|---|---|
| `status.circleci.com` | 2 | CircleCI [Website Terms of Use](https://circleci.com/legal/terms-of-use/), last updated 2024-07-30, apply to circleci.com, its subdomains and associated sites. They limit CircleCI Content use to personal/noncommercial access and prohibit copying, downloading, archiving, publishing and distribution. | `unclear` | `restricted` for copying/derivatives | `restricted` for copy/archive | `restricted` | Statuspage operator, exact association/terms link, incident dates and terms then applicable need confirmation; source-specific ownership unreviewed. |
| `blog.thousandeyes.com` | 2 | ThousandEyes [Legal Resources](https://www.thousandeyes.com/legal/) returned 403 to direct retrieval. A search-index snippet indicates a terms transition after Cisco's acquisition, but neither the operative current terms nor their scope was verified. | `unclear` | `unclear` | `unclear` | `unclear` | Official terms were not accessible in this pass; ownership and historical blog-page terms are not established. No restriction or permission is inferred from the search snippet. |
| `code.google.com` | 2 | Google's [Terms of Service](https://policies.google.com/terms?hl=en), effective 2026-07-30 (India version retrieved), cover Google services and distinguish Google, user and third-party content. User retains ownership of user content; Google's license is for operating services. | `unclear` | `unclear` | `unclear` | `unclear` | The Chromium issue pages are historical and the service is retired. Current terms do not establish the 2012-era terms, Chromium contributor license, commenter rights, or page-specific reuse permission. |
| `blog.travis-ci.com` | 2 | Travis CI GmbH [Terms of Service](https://docs.travis-ci.com/legal/terms-of-service/), marked “as of 05/2018,” say their subject is use of Travis CI software and govern customer relations. They do not establish rights to public blog articles. | `unclear` | `unclear` | `unclear` | `unclear` | The terms are not article reuse terms; blog authorship, page notices, current operator and publication-specific rights remain unresolved. |
| `brew.sh` | 1 | Homebrew's [BSD 2-Clause license](https://github.com/Homebrew/brew/blob/main/LICENSE.txt) covers the `Homebrew/brew` software repository. It does not, by itself, license the separate `brew.sh` incident article. | `unclear` | `unclear` | `unclear` | `unclear` | No website/article license or permission was established. Verify the article's author and page-level notice; do not extend the repository code license to prose. |
| `docs.google.com` | 1 | Google [Terms of Service](https://policies.google.com/terms?hl=en), “Content in Google services,” says users retain rights in their content and grants Google rights to provide the service. It is not a reader license to a publicly shared document. | `unclear` | `unclear` | `unclear` | `unclear` | Document owner, authors, exact sharing/license notice and historical terms are unknown. Publicly viewable link does not clear retrieval, processing, storage or redistribution. |
| `razorpay.com` | 1 | Razorpay [Website Terms of Use](https://razorpay.com/terms/), “Permitted Use” and “Intellectual Property,” identify Razorpay Software Limited as operator, reserve content rights, and prohibit copying, republishing, uploading, posting or distributing site content without prior written permission. | `unclear` | `unclear` | `restricted` for copying/storing the page | `restricted` | The terms govern current Razorpay.com, but the reviewed source is a Razorpay blog article and historical terms/author/third-party elements were not established. No automated-access ban was identified. |
| `datatracker.ietf.org` | 1 | IETF Trust [Copyrights and Licenses](https://trustee.ietf.org/assets/the-ietf-trusts-copyrights-and-licenses/) says IETF RFCs/Contributions are licensed under Trust Legal Provisions; some pre-TLP RFC rights were assigned, and other contributions can have individual licenses. | `unclear` | `unclear` | `unclear` | `unclear` | The source is RFC 789, predating the Trust. Its specific asset-register entry, governing historic license, authorship and applicable terms were not checked; general IETF licensing cannot decide this item. |
| `digital.ai` | 1 | Digital.ai [Website Terms of Use](https://digital.ai/terms-of-use/) say they govern websites, subdomains, pages and content owned/operated by Digital.ai or affiliates. They reserve rights in site content, including material owned by licensors or other providers; no general reader reuse license is stated. | `unclear` | `unclear` | `unclear` | `restricted` absent a page-specific license or other permission, for content covered by these terms | The source is on Digital.ai's blog subdomain, but the post's author/third-party components and terms applicable at publication are not established. |
| `www.twilio.com` | 1 | Two targeted searches for official Twilio website terms/reuse policy did not surface a usable authoritative source in this pass. No terms are cited as evidence. | `unclear` | `unclear` | `unclear` | `unclear` | Stop research after two unsuccessful targeted attempts. Identify publisher/author, current and historical applicable terms, page notices and third-party content in a later batch review. |
| `codeascraft.com` | 1 | An official Etsy [IP policy](https://www.etsy.com/legal/ip/) was located, but direct retrieval returned 403. It is not established as blog reuse terms; no applicable article license was verified. | `unclear` | `unclear` | `unclear` | `unclear` | Verify blog ownership/operator, author, publication-era terms, page notice and embedded third-party content. The URL/domain alone is not rights evidence. |
| `www.fastly.com` | 1 | Fastly [Terms of Service](https://www.fastly.com/terms), last updated 2025-11-04, are a binding agreement for use of Fastly Services between Fastly and Subscriber; documentation license is limited to use of those Services. | `unclear` | `unclear` | `unclear` | `unclear` | These are customer/service terms, not clearly terms for readers of Fastly's public blog. Establish blog-specific policy, article ownership and historical applicability. |
| `blog.turso.tech` | 1 | Turso's former [Terms of Use](https://turso.tech/terms-of-use) now redirects to Supabase [Terms of Service](https://supabase.com/terms), whose defined Services are hosted database/platform services, not clearly blog content. A search-indexed prior Turso ToU contained content reuse restrictions, but its version and applicability to this post are unverified. | `unclear` | `unclear` | `unclear` | `unclear` | The current redirect and secondary search snippet do not prove which entity owned the 2023 post or which terms governed its publication. No rights conclusion is carried over from superseded terms. |
| `openai.com` | 1 | OpenAI [Terms of Use](https://openai.com/policies/terms-of-use/), effective 2026-01-01, apply to individual Services and associated software/apps/websites and prohibit automatic/programmatic extraction from those Services. They do not provide a general reader license to OpenAI-authored blog articles; business/API terms differ. | `unclear` pending whether the blog page is a covered Service and historical terms | `unclear` | `unclear` | `unclear` | The source is a 2023 blog post. Current terms post-date it; verify page-level rights, applicable publication-era policy and whether the content falls within their defined Services. |

### Batch 4 content-quality and eligibility result

No source-page body was retrieved. All 18 records remain `unverifiable` and
`not_inspected`. Publisher policies only provide conditional screening
signals; no individual record is cleared. Existing per-record rights and
content-review decisions remain unchanged.

Across batches 1–4, publisher-level screening has covered 49 of 130 hosts and
161 of 242 records. The remaining 81 records span 81 unassessed hosts. All 242
original sources still require page-level provenance, historical applicability
and rights review; source-content quality review remains outstanding for all
242. No source has been approved for processing, storage, redistribution or
inclusion in the v1 freeze by this publisher-level research.

## Remaining work

The remaining 81 records span 81 publisher hosts outside the four completed
batches. Continue bounded publisher research, then complete individual-page
rights and provenance checks before any authorized source-content inspection.
All 242 records remain `unverifiable` for content quality; no publisher-level
screening result substitutes for source-level permission or a corpus freeze.
