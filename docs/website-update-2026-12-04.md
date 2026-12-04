# Public-source refresh, 4 December 2026

Retains the full visual homepage restored on 14 November, Forbes hero, compact
four-case experience grid, all feedback, recognition photography, media, research
impact and speaking galleries. No new CV supplied; historical details retained.

## Added

- Genesis Procurement go-live, reported by Joyjit on 27 November: Slough and
  Amsterdam, procurement expertise and AI-supported decisions. One enterprise
  feature uses the hands-on collaboration photograph as lead and the team photo
  as support. Each opens individually. The full post links to all five images.
  EPAM experience details now record the event and cross-functional collaboration.
  This does not establish sole product ownership or convert evaluated savings
  into realised savings. No confidential stakeholder feedback has been exposed.
- PowerLine KG & Corpus: inspected the public README through the GitHub connector.
  Linked beside the GLOW paper on the homepage and research page, with a resource
  entry and publication details. 85 human annotations and a separate 255-record
  mixed-provenance companion overlap across 255 unique InsPLAD images. The
  companion contains 70 human-labelled and 185 template-generated descriptions.
  No model predictions, experimental splits or simulation outputs are released.
- Low to Grow's 22 June 2026 recap, read in full, linked from the existing podcast
  card and added to the press archive. It discusses reflective leadership and
  deliberate communication. It is a companion article, not another interview.
- Ninth independent impact example: Andrew L. Hufton's April 2023 Patterns
  editorial links to the Chatterjee/Dethlefs paper while discussing ChatGPT's
  capabilities and authorship responsibilities. Read the full PMC editorial;
  cross-checked linked PII S2666-3899(22)00323-3 against PubMed 36699746. This is
  editorial engagement, not evidence that this paper determined publisher policy.

## Retrieval scope and image decisions

- Bluesky author feed: fetched posts_no_replies, limit 100; 20 feed entries,
  including 16 own posts and four reposts, no cursor. Feed exhausted back to
  account launch, with overlap covering the previous November audit. Read new
  27 November post in full and checked author identity. Reposts were attributed
  to their original authors rather than treated as new Joyjit achievements.
- Downloaded and visually inspected all five original gallery attachments of
  the new go-live post. Selected image 4 (Joyjit working with a colleague) and
  image 1 (team with Genesis Supply banners). Image 2 is a team dinner; image 3
  shows another person leading a discussion; image 5 offers a less clear view of
  Joyjit. Those three remain accessible through the full post, without duplicate
  cards. Two new local JPEGs retain the original bytes and 1600 × 1200 dimensions.
- LinkedIn: public indexed activity yielded the complete Genesis post, including
  business vision, roadmap, procurement end users, Procurement CoE, IT&D Supply,
  EPAM and BCG collaboration. Public activity also showed the open corpus release,
  AAAI reflection, Innovation Awards and Barclays panel reports, GLOW presentation
  and Lloyds attendance. These were reconciled against existing records. A direct
  profile open returned an older cached November snapshot; another direct variant
  was inaccessible. No authenticated feed or private posts were read. Bluesky
  supplied the complete original photographs of the new event.
- Institution/employer/organiser discovery: name searches across Hull,
  Loughborough, EPAM, LinkedIn organisation mentions, awards and panels. Hull's
  business collaboration page and HPC research-output listings corroborate
  existing work; no additional new personal award or completed talk verified.
- LDR publications: downloaded current full HTML and inspected all matching
  Chatterjee entries, accounting for duplicate category sections. The 24 unique
  matching records were already represented. Publications by other LDR authors
  were not attributed to Joyjit. Existing author-list corrections retained.
- ResearchGate: matching profile retrieved, but returned the same 40,203 reads
  snapshot and an older crawl date. Retained 14 November observation date.
  Google Scholar inaccessible, so retained 964 citations, h-index 12 and i10 14
  with their 3 November snapshot date. No totals combined across platforms.
- Independent-use search: exact Patterns DOI/PII and Wind Energy DOI, paper-title
  variants, scientometric-review title and XAI4Wind. Inspected the full Patterns
  editorial and publication identity as above. Other bibliography-only or
  ambiguous results were not upgraded into claims of adoption or partnership.
- News/interview/podcast discovery: full Low to Grow publisher recap inspected.
  Existing Forbes, podcast, Green Talents, IEEE and WindEurope material retained.
- Facebook, YouTube and X: targeted exact-name/handle searches returned no new
  verifiable primary result. Direct X profile was inaccessible. Search surfaced
  old mirrors, which were not treated as a current account audit. No claim to
  complete private/gated social coverage is made.

Primary links are retained in content/sources.json, media.json and the displayed
features. Selected new imagery comes from the complete post, not image-search
thumbnails. No new paper PDF was added; existing audited downloads are preserved.

## Validation

- Deterministic build of three portfolio pages and three compatibility routes.
- Local paths, anchors, headings, image alternatives, safe URLs and no em dashes.
- 43 Python tests and 13 JavaScript tests passed; git diff whitespace check passed.
- Added a regression check that each Genesis photograph appears once on the
  homepage, protecting the single shared event presentation.
- Connected UI inventory returned no apps or browsers. Browser desktop/mobile
  visual QA unavailable. Responsive styles stack the new photo feature on mobile;
  original images, dimensions, accessible captions and viewer links inspected.
- Publication and live-release verification recorded after deployment below.
