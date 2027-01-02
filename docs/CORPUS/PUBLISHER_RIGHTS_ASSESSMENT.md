# Postmortems.app Publisher Rights Assessment

> **Status:** Preliminary research; not legal advice or legal clearance.
> **Research batches:** 1–2 of approximately 13 planned publisher batches.
> **Evidence checked:** 2027-01-02.
> **Records screened:** 113 of 242 records across 20 publisher hosts.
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

The current [`docs/PLAN.md`](../PLAN.md) identifies Wikimedia Wikitech as the
approved initial corpus and describes first-party GitHub, Cloudflare, and
Google Cloud reports as a conditional expansion after the pilot and rights
review. This Postmortems.app collection is not the plan's approved v1 corpus.
For this batch, recommend **exclude these 88 records from v1**; retain them as
blocked candidates for a separately approved expansion only after the remaining
publishers and page-level exceptions are reviewed. This does not substitute for
the plan's Wikimedia rights and quality gates.

## Scope assessment: Wikimedia Wikitech versus Postmortems.app

The approved v1 starting corpus remains **Wikimedia Wikitech**, not
Postmortems.app. This follows both [`docs/PLAN.md`](../PLAN.md) §0 and
[`docs/CORPUS/CORPUS_SPECIFICATION.md`](CORPUS_SPECIFICATION.md) §§1 and 5.
No scope revision is proposed or implied here.

### Why Wikitech was selected

The plan ties Wikitech to a documented incident-learning workflow: the
first-party [Incident review ritual](https://wikitech.wikimedia.org/wiki/Incident_review_ritual)
describes variable incident-report quality and the difficulty of extracting
lessons across documents. The candidate collection deliberately mixes incident
reports, operational runbooks, and selected follow-up records, creating a
testable path across symptoms, systems, response, and documented actions.
The source dossier identifies candidate families with different mechanisms
(database/read-only, switchover configuration, proxy/depooling, and search
dependencies), rather than selecting by volume alone. This is a research
selection rationale, not proof that the final collection is eligible or
sufficient.

### Different corpus roles

| Corpus | Intended role | Current evidence and boundary |
|---|---|---|
| Wikimedia Wikitech | Small curated **initial v1 pilot** of incident reports, relevant operations documentation, and only eligible follow-up references. | The plan and dossier identify candidate pages and a meaningful cross-document hypothesis. The current incident-documentation category reports 593 members, including draft and in-review subcategories; that changing discovery index is not itself a curated or eligible corpus. Phabricator task access/content rights remain separate unresolved checks. |
| Postmortems.app | **Conditional external expansion/benchmark candidate**, not the v1 default. | Its pinned inventory is reproducibly audited and has 242 index records across 130 source hosts. The records point to heterogeneous external publishers; index-record licensing does not clear linked source content. Only a preliminary rights screen exists for 20 hosts/113 records after batch 2, and no source-page quality review is complete. |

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

Keep the Postmortems.app rights work as a **conditional expansion assessment**.
It is valuable for evaluating possible later source diversity but does not
replace Wikitech's approved initial role. At present, neither collection is
ready to be called the frozen v1 corpus: Wikitech still needs its authorized
subset and Gate S evidence, while Postmortems.app's publisher and page reviews
are substantially incomplete. Do not begin ingestion or model/data processing
for either source collection before the applicable corpus decision and rights
gate.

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

## Remaining work

The other 129 records span 110 publisher hosts outside the first two batches.
They require bounded publisher batches, authoritative terms evidence,
publication-period
and page-specific applicability checks, and explicit handling of third-party
content. All 242 records still require authorized source-content inspection
before assigning content-quality ratings. No source is eligible for ingestion
or redistribution based on this batch.
