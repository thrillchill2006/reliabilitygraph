# Postmortems.app Publisher Rights Assessment

> **Status:** Preliminary research; not legal advice or legal clearance.
> **Research batches:** 1–3 of approximately 13 planned publisher batches.
> **Evidence checked:** 2027-01-02.
> **Records screened:** 143 of 242 records across 35 publisher hosts.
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
| `status.pagerduty.com` | 2 | PagerDuty's status hostname appears to publish incident entries, but PagerDuty's [Terms of Service](https://www.pagerduty.com/terms-%20of-service/) govern its hosted services/customer relationship. No status-page content reuse license was established. | `unclear` | `unclear` | `unclear` | `unclear` | Identify the status-site operator, page-specific terms/notices, authorship and historical terms for these entries. |
| `m.signalvnoise.com` | 2 | 37signals LLC [Terms of Service](https://37signals.com/policies/terms/) reserve company/licensor rights in Services and prohibit duplicate/copy/reuse of HTML/CSS/JavaScript/visual design without written permission. User-submitted materials remain user-owned. | `unclear` | `unclear` | `unclear` | `unclear` | The text restriction is not explicit for blog prose. Determine author/publisher ownership, publication-era terms and page notices. |
| `help.salesforce.com` | 2 | Salesforce [Website Terms](https://www.salesforce.com/company/legal/sfdc-website-terms-of-service/) say site content may not be used without permission or law. [Salesforce Intellectual Property](https://www.salesforce.com/company/legal/intellectual-property/) lists website text and images as copyrighted works. | `restricted` | `restricted` | `restricted` | `restricted` | No source-wide or page-specific reuse grant was located. Historical versions and possible support/attribution exceptions remain unresolved. |
| `circleci.com` | 2 | CircleCI [Website Terms of Use](https://circleci.com/legal/terms-of-use/) limit CircleCI Content to personal, non-commercial use and prohibit copying, downloading, publishing, distribution or other reuse. | `restricted` | `restricted` | `restricted` | `restricted` | Terms are directly applicable to circleci.com. No explicit permission for a public corpus or model processing was established. Check publication-era terms and third-party material. |
| `status.discordapp.com` | 2 | Discord [Terms of Service](https://discord.com/terms?status=live) say Discord retains intellectual-property rights in Discord-authored content and third-party rights remain separate. Historical terms versions are archived, but no status-page reuse grant was located. | `unclear` | `unclear` | `unclear` | `unclear` | Confirm status-page operator, publication dates, governing terms at those dates, author/controller and page-specific notices. |
| `blog.heroku.com` | 2 | Heroku's [agreements page](https://www.heroku.com/policy/agreements/) lists customer and product agreements. It does not establish rights to public blog articles or incident-review text. | `unclear` | `unclear` | `unclear` | `unclear` | Confirm whether blog pages link to separate website terms, publication-era ownership and authorship, and embedded third-party material. |
| `www.reddit.com` | 2 | Reddit's [User Agreement](https://redditinc.com/policies/user-agreement-august-16-2024) says user content remains separate, all Reddit Materials remain Reddit/third-party property, scraping is prohibited except under permitted robots.txt or separate agreement, and redistribution requires rights. | `restricted` (automated scraping); `unclear` (processing/storage) | `unclear` | `unclear` | `restricted` absent individual rights | Identify each author/controller, whether Reddit or a user owns the post, publication-era terms and exact reuse basis. |
| `gocardless.com` | 2 | GoCardless provides [website terms](https://gocardless.com/legal/customers) and commercial agreement pages, but no page-specific reuse license or publisher-level blog-license evidence was established. | `unclear` | `unclear` | `unclear` | `unclear` | Check each blog page footer, publication-era terms, author ownership and third-party embedded material. |
| `www.datadoghq.com` | 2 | Datadog [Website Terms](https://www.datadoghq.com/legal/terms/) reserve Datadog/licensor rights and grant only limited, revocable, personal, non-commercial access/display for Site Content. | `restricted` | `restricted` | `restricted` | `restricted` | Terms are directly applicable to datadoghq.com. No corpus/public redistribution license was established. Verify whether blog pages link to these terms and whether third-party material creates exceptions. |
| `blog.sentry.io` | 2 | Sentry's [Terms of Service](https://sentry.io/terms/) govern the customer service and retain Sentry/licensor rights. No public blog reuse license was established. | `unclear` | `unclear` | `unclear` | `unclear` | Confirm which terms govern the blog, publication-era terms, authorship, page notices and embedded third-party material. |
| `slackhq.com` | 2 | Slack legal materials govern Slack Services, workspace users and customer content; they do not establish a reuse grant for public SlackHQ blog prose. | `unclear` | `unclear` | `unclear` | `unclear` | Identify publisher/controller and page-specific notice/terms at the historical publication dates. |
| `hacks.mozilla.org` | 2 | Mozilla [Websites & Communications Terms](https://www.mozilla.org/about/legal/terms/mozilla/) say Mozilla-authored communications are generally shared under open licenses, while third-party content may carry separate notices or require permission. | `unclear` | `unclear` | `unclear` | `unclear` | The general open-license statement is not a complete page clearance. Inspect each page's footer/license notice, imported quotations/media and author-specific terms. |
| `lkml.org` | 2 | LKML mirrors Linux kernel mailing-list posts. Kernel.org [legal disclaimer](https://cdn.kernel.org/legal.html) covers kernel.org content under CC BY-SA 4.0, subject to third-party contributor copyrights and distributed software licenses. LKML itself has no verified reuse grant. | `unclear` | `unclear` | `unclear` | `unclear` | Do not treat lkml.org mirroring or kernel.org terms as a license for each mailing-list author's post. Obtain author/controller and page-specific copyright evidence for both 2009/2012 messages. |
| `github.com` | 2 | GitHub [Terms of Service](https://docs.github.com/terms-of-service) distinguish repository/User Content and public fork licenses. One record is GitHub-authored blog history; the other is a Valve-authored GitHub issue. | `unclear` | `unclear` | `unclear` | `unclear` | No GitHub-wide license was established for historical blog text or issue prose. Check page-specific license/notices and each author/controller's rights. |
| `slack.engineering` | 2 | Slack Engineering is a Slack-operated technical publication, but no separate article reuse/license evidence was located. Slack service terms do not establish a public article redistribution grant. | `unclear` | `unclear` | `unclear` | `unclear` | Identify publication-era terms, article authors, page notices and third-party embedded material. |

### Batch 3 content-quality and eligibility result

No original source page was retrieved or reviewed. The 30 records therefore
remain `unverifiable` and `not_inspected`. The direct restrictions in the
Salesforce, CircleCI and Datadog terms are current-site screening signals, not
findings for historical page ownership or publication-era terms.

Across batches 1–3, screening has touched 35 hosts and 143 records. The
remaining 99 records span 95 hosts. No individual source is cleared, and no
existing per-record rights or content-review decision changed.

## Remaining work

The remaining 99 records span 95 publisher hosts outside the three completed
batches. They require bounded publisher batches, authoritative terms evidence,
publication-period and page-specific applicability checks, and explicit
handling of third-party content. All 242 records still require authorized
source-content inspection before assigning content-quality ratings. No source
is eligible for ingestion or redistribution based on the completed preliminary
batches.
