# bopaero-embeds — revision history & rollback guide

Single source of truth for the code embedded in bopaero.com Squarespace pages.
Edit a data file or component, run `python3 tools/build.py`, `git push` — every page
carrying the stub updates within ~10 minutes. No pasting.

---

## v2026-11-30.2 — SF50 fuel burn 70 GPH (Cirrus published figure)

Raymond 2026-11-30: SF50 G3 and the pre-owned G1 both use Cirrus's published
economic average, 469 PPH / 70 GPH (cirrusaircraft.com/smartlift), instead of
57 (G3, best-economy) vs 69 (G1). Calculator fuel/oil ≈ $546/hr at $7.71 Jet-A.

## v2026-11-30.1 — calculator: cost per flight hour includes fuel & oil, no capital

Raymond's rule (2026-11-30): every per-hour cost includes all fixed and operating
costs incl. fuel and oil, excludes the pilot and does not spread the capital into it,
with a note saying so. "Estimated Ownership Cost per Hour" ((Program Cost + fee ×
years) ÷ total hours, no fuel) became **Estimated Cost per Flight Hour** = Annual
Program Fee × shares ÷ hours + live fuel & oil. Years of Ownership no longer changed
the answer, so the box was removed (Raymond's call); telemetry calc_run drops
`years`. Fuel burn matched to the customer comparison: SF50 57 gph (was 59), SR22T
18.5 (was 18); fallbacks $446 / $137. **** footnote rewritten (included / excluded).
Rollback: revert this commit and rebuild.

## v2026-10-29.1 — telemetry counts visits that reach the enquiry form

The first real report (6 weeks to 2026-10-29) could not show the step that produces
leads: `form_reached` was in the Worker's accepted metrics since day one, but nothing
sent it. Now the collector counts it once per visit when the LeadConnector enquiry
form (`iframe[src*="/widget/form/"]`) is in the middle half of the screen.

- **The footer's "Stay in the loop" signup is the same kind of iframe** (form
  `cZxUaLZWt1WN9nJB2o4t`, inside `<footer>`, on locations/news/leasing). Anything in
  `<footer>` is skipped, or every visit reaching the bottom of those pages would count
  as an enquiry. Program forms: SF50 `rLWiCc182cQhotFVh2fD`, SR22T `Bzl2PdCd3Uy1ICuwV8y9`.
- Visibility only. The iframe is cross-origin; nothing typed into it is or can be seen.
- Check: `bash tools/testbed/form-reached-check.sh` (desktop + phone, headless Chrome).
  Proven to fail with the footer rule removed.
- `python3 tools/build.py` with no arguments does NOT rebuild `news` (collection
  component) - build it by name when the shared collector changes.
- Counts start 2026-10-29; earlier report windows have no form figures.

## Unreleased — /news, press watcher, scheduled publishing

### /news, run from the repo
`components/news/` + `data/news/*.json`. First **collection** component: one mount
renders many data entries. `COLLECTION_TEMPLATE`/`COLLECTION_STUB` in `build.py`,
newest-first ordering decided at build time so a post cannot be filed out of order by
hand, and the filename becomes the slug and the deep-link anchor
(`bopaero.com/news#2026-09-18-...`), which is what gets pasted into an email.

Adding a post = committing one JSON file. Raymond removed the Squarespace page title
and the heading now ships with the component, so heading and content live in one place.

**Tags are a controlled vocabulary** — `Program, Aircraft, Event, Press, Community`,
enforced by `lint_news()` at build time. Raymond exports to LeadConnector and
QuickBooks Online, both tag-aware; free text would hand them "Event"/"event"/"Events"
as three categories. The lint was tested by breaking it: bad tag, bad date, missing
title all abort the build.

Post bodies are authored HTML, so `richText()` runs a DOM-based allow-list
(`p|br|strong|b|em|i|ul|ol|li|a|span`, `on*` handlers and `javascript:` URLs stripped).
The files are ours, but a component that injects arbitrary HTML into a customer page is
a habit worth not forming — and a stray unclosed tag now damages one post, not the page.

### Press watcher — `tools/press_watch.py` + two workflows
Daily. Exact-phrase Google News queries for `"bop Aero"` and `"BOP AERO SERVICES"`,
wire-scoped variants, plus a co-mention query requiring both `"Elite Aircraft Services"`
and `"bop Aero"` so a partner's own news does not arrive unless it concerns us. A hit
opens a `press-watch` issue; adding the **`publish`** label runs `press_publish.py`,
which writes the post, rebuilds and pushes. Closing the issue does nothing.

**The company has no indexed press coverage** (checked 2026-09-18: exact phrase returns
0, control phrases return 100). So this watcher is silent by design, which is also what
a broken watcher looks like. Two guards:
- a **control query every run** — if a phrase guaranteed to have coverage returns
  nothing, the job FAILS. A changed feed or query syntax cannot read as "no news".
- a **Monday heartbeat** comment on one long-lived status issue, so a schedule that
  stops firing is visible without an issue per day.

Only a summary and a link are ever published from a third-party mention, never the
release text. Publishing is **refused** while `link:` is a Google News URL — those are
JS-only redirects that do not resolve server-side, so they must not sit on the live site.

**The summary-and-link rule is enforced by the build** (2026-10-10, `lint_summary_link()`
in `build.py`). Until then it was only a sentence in the issue template: nothing stopped
a whole article being pasted into `body:`, or a JSON file committed by hand. Now any post
whose `link` leaves bopaero.com must have `linkText`, a publisher address rather than a
Google or Bing redirect, and at most 600 characters of visible text. The check sits in
`lint_news()` because all three routes to the page pass through it: a hand-committed
file, a scheduled post, and the `publish` label. `press_publish.py` additionally refuses
a press mention with no `link` at all. Our own releases are exempt - no `link`, or a
link to bopaero.com - and run in full; to cite an outside page from one, put an `<a>`
in the body. First post under the rule: the AIN article, 2026-10-01.

### Traps worth remembering
- **Loose matches must not open issues.** The partner query's first live run returned
  a sports-car story naming none of our terms. An issue a day of that teaches the label
  to be ignored, which costs the real mention its notification. Items whose headline and
  summary never say "bop aero" are now summarised, not notified — and deliberately NOT
  recorded as seen, so the same story can still become an issue if our name appears in
  it later.
- **`git diff` cannot see a file git has never tracked.** The workflow committed
  `data/press-seen.json` only when `git diff --quiet` reported a change, which it never
  does for a brand-new file. So the file was never committed, every run started with an
  empty memory, and the first real mention (AIN, 2026-10-01) opened a new issue every
  day: #3-#10. Fixed 2026-10-10 by staging first and comparing `--cached`; the file is
  now seeded with that mention. The record step also runs after a failed watch step.
- **One refused feed request must not fail the run.** Runs on 2026-10-06 and 2026-10-10
  died in the watch step within five seconds; the others that week passed. The logs
  were not readable when this was written, so the cause is inferred, not confirmed: a
  single request to Google News turned away from a shared runner address. `fetch()` now
  retries (5s, 20s, 60s) before failing, and every failure writes its reason as an
  `::error::` annotation, so the next one says why on the run page and in the email.
- **Google's `<description>` is usually just the headline again.** Using it as a summary
  puts the title on the page twice. Drafts now leave it blank with a prompt.
- **A teaser must not render the full post.** The first homepage mock rendered the
  entire press release and buried every section below it. `data-limit`/`data-more` now
  imply excerpt mode: one paragraph, title linking to the post's anchor.
- **A string match that fails silently is a wasted build.** Two `component.js` patches
  no-opped because the file uses a literal `→`, not `\u2192`. Only the one with an
  `assert` reported it. Assert on every scripted replacement.

### Scheduled publishing — `tools/news_schedule.py`
Built for a release timed against another company's announcement. A post in
`data/news/_pending/` carries `publishAt` (timezone offset **required** — "1 PM" in
whose zone?) and is genuinely absent from the bundle, not hidden inside it, so the text
is not on a public URL before its time. Checked every 5 minutes through the day;
`workflow_dispatch` with a slug publishes early, deleting the file cancels.

Every pending post is validated on **every** run, so a bad field fails days early
rather than silently at the moment it was meant to go out. Verified against seven
cases: five refused, one held, one published.

**Timing is approximate and cannot be made exact.** GitHub cron runs late under load
and `news.js` is CDN-cached for 10 minutes. Only pre-shipping the text inside the
bundle would be precise, and that leaks the release. Actual result on the first live
run: dispatched 13:00:12 EDT, live on the CDN 13:01:15.

### First real post — Elite Aircraft Services, 2026-09-18 13:00 EDT
bop Aero named Elite Aircraft Services preferred SF50 training provider; timed to
Elite's own release. Published in full — our own release, unlike a third-party mention.
GitHub's cron is unreliable at :00, so a precise local trigger fired the publish and the
cron stood as backstop; a double-fire is harmless (the second finds nothing pending).

The sample placeholder was removed in the same change — "Sample post — replace me" must
not sit beside a press release when press traffic arrives.

Raised before publication: the About boilerplate describes bop Aero as SF50-only while
the site carries a full SR22T program, and that paragraph is what journalists copy
verbatim. **Raymond declined — the Elite agreement is SF50-limited. Released as written.**

### Placement — settled
Teaser rejected for the home page (it is a video) and for Overview: a press release is
news to someone who already knows you and an interruption to a first-time visitor.
Settled instead on discoverability — Raymond put **News** under the **Company** nav
folder and **Latest News** in the footer (both verified live). Teaser capability is
built and pushed but **inert**; Members page is the candidate if `/news` shows traffic.

---

## Unreleased — inherited trackers removed, in-house telemetry

### Third-party trackers
Raymond asked for scroll/click heatmaps. The audit found **Hotjar already running**
(site `6514913`), installed by a former administrator into an account he does not
control. Hotjar records session replays and these pages carry contact forms, so
visitor-entered text may have been captured with no way to audit or delete it.
**HubSpot** (`242952665`) was also present, loading but dormant. Both lived in
Squarespace Code Injection, not in any block this repo manages; both removed and
verified gone at runtime across all eight pages (0 requests, `window.hj` undefined,
external scripts 39 → 33-35). GA4 `G-WRQ5HZ3LSW` and Meta Pixel `1440364841153214`
are Raymond's own and stay; LeadConnector (forms + chat bubble) untouched.

### Telemetry, built rather than bought
`components/_shared/telemetry.js` + `workers/`. **Aggregate only: no row anywhere
represents a single visit.** Beacons are folded into counters on arrival and the
payload discarded — no cookies, no session id, no form values, no replay. That keeps
it inside the "usage data / network activity" the existing privacy notice already
covers, so nothing needed redrafting.

Collects scroll milestones, click position binned to a 20×40 grid, the named control
clicked, and calculator milestones (opened, calculation run, share count changed, jump
CTA). Worker at `bopaero-telemetry.compilotrc.workers.dev`, D1 `bopaero-telemetry`,
90-day retention swept nightly, `/report` token-gated. Report format agreed as an
artifact before any of it was deployed.

### Traps worth remembering
- **Beacons must be `text/plain`, never `application/json`.** A non-safelisted
  Content-Type forces a CORS preflight `sendBeacon` cannot perform, so the browser
  discards the request — no console error, no failed request in the network panel, and
  `sendBeacon` still returns true. The first live beacon reported success and nothing
  arrived. Only querying the database caught it.
- **Scroll depth needs a timer as well as scroll events.** Events are throttled or
  suppressed in background tabs, webviews and automation; depth recorded nothing at all
  until a 1s sampler was added.
- The `/collect` endpoint is public, so `clean()` is the security boundary and is
  tested against hostile input, not the happy path — including an event named
  `DROP TABLE metrics` that must never become a stored value.

---

## v2026-09-15.2 — design system, share selector, in-page CTA

### Design
Audited bopaero.com computed styles and rebuilt the embeds on a shared token layer
(`components/_shared/tokens.css`, prepended to every component by build.py, scoped to
`.bop-embed`). **Edit brand values there, never in a component.**

| | Before | After |
|---|---|---|
| Buttons | Bootstrap `#dc3545` / `#28a745` | orange pill + outlined pill |
| Body type | Arial | proxima-nova |
| Corners | 6px | full pill (300px), matching the site |
| Focus ring | Bootstrap blue | navy |
| Usage note | inherited full-size orange | 13px grey italic |
| Footnotes | inherited orange | `#333` |

Measured tokens: Archivo Black headings (tracking −0.02em), proxima-nova body weight
300, orange `#FF6700`, navy `#003767`, ink `#282D30`.

**Container queries replace media queries.** These are embeds: the block can sit in a
narrow column on a wide screen, where `max-width:900px` never fires. Verified — at a
1384px window, narrowing the block to 420px collapses the grid.

### Calculator
- **Ships open.** Collapsed, most visitors never reached the numbers.
- **Share selector** (1..N, capped at what is for sale — 8 SF50 / 14 SR22T) drives every
  share-dependent figure from one function: program cost, annual fee, entitlement,
  scheduling limit, heading, footnote phrase, per-hour cost.
- Confirmed by Raymond: multi-share pricing is **strictly linear**; a reservation block
  is **per share** so the scheduling limit scales.
- SR22T hours placeholder was hard-coded at 175 against a 96-hour cap — now data-driven.
- **In-page jump CTA**, delivered from the bundle with no Squarespace work. Verified on
  a real phone by Raymond.

### Traps worth remembering
- The accordion shipping open moved the image-wake fix out from under the `toggle`
  event, which no longer fires on load — it runs at init too, or the photos silently
  never load.
- Never re-inject `addendumHtml` to update the footnote: `fuelNoteEl` is captured from
  inside it, and re-injecting orphans it so the live fuel price vanishes.
- IntersectionObserver and scroll events are throttled in background tabs and some
  webviews, and never deliver even the first IO callback — the CTA carries a geometry
  fallback for that.

---

## v2026-09-15.1 — first full release: all 8 embeds on the loader

The site went from eight hand-pasted copies of two components to eight six-line
stubs served from one build.

### Live-site corrections shipped

| What | Before | After |
|---|---|---|
| SF50 annual program fee | $131,291 | **$136,178** |
| SR22T program cost | $95,677 | **$100,956** |
| SR22T annual program fee | $30,522 | **$33,976** |
| SR22T share footnote | "16 available" | "16 total, 15 available for purchase, 14 currently remaining" |
| SF50 share footnote | "one of eight available" | "9 total, 8 available for purchase" |
| Shares row | not shown | "8 of 9" / "14 of 16" |
| Per-hour cost above the usage cap | understated ($361/hr at 150 hrs) | hidden; warning only |
| Calculator photos | intermittently never loaded | load on accordion open |
| Usage note | inherited full-size orange body copy | 13px grey italic |
| Footnotes | inherited orange | #333 |

The pricing errors understated a 5-year SR22T by roughly $22.5k.

### Structural
- Public repo + GitHub Pages (`main` `/docs`) on `embeds.bopaero.com`, Let's Encrypt
  cert, HTTPS enforced.
- `sr22t-pilots-v` / `-v-1` unpublished (they advertised a DIFFERENT product: unit-based
  1/8th share) with 301s to `/sr22t-fractional-ownership-program-pilots`.
- `/travel-model-test` unpublished — it was serving a Google Maps API key.
- Registry now watches the stubs themselves, so a stray Squarespace edit shows as drift.

### Known-good state
Verified live on every page: values, a real calculation, both photos, mobile at 390px,
maps (SF50 no circles + dashed 100°W divider; SR22T 207mi circle on hover).

---

## Open to-dos

### Open: news follow-ups (2026-09-18)
- **Members-page teaser** — stub ready, nothing pasted. Decide once `/news` has traffic.
- **`summary` field for teasers** — a press release's dateline currently becomes the
  blurb ("FLORENCE, Ky. — September 18, 2026 — ..."). Only matters once a teaser mounts.
- **Ask Elite to link back** to the post anchor — a co-mention is exactly what the
  watcher now looks for, and it would be the first live end-to-end test of the
  issue → `publish` label → post chain on a real mention.
- **`press-publish.yml` commit/push step is still unexercised.** The refusal path ran
  for real (issue #1); the success path has only run locally. Approving the first
  genuine mention through the label will prove it.

### Closed: section reorder — DONE on all six pages (2026-09-16)
PRICING moved above SAFETY everywhere. Final order on all six:
Hero / HOW IT WORKS / **PRICING** / SAFETY / AIRCRAFT FEATURES / NEXT STEPS.

Measured after, calculator position:

| page | mobile (390x844) | desktop (1280x900) |
|---|---|---|
| sf50-pilots | 4.9 | 2.8 |
| sf50-nonpilots | 4.5 | 2.9 |
| sf50-nonpilots-business | 5.1 | 2.8 |
| sr22t-pilots | 5.2 | 3.1 |
| sr22t-nonpilots-personal | 4.3 | 3.0 |
| sr22t-nonpilots-business | 5.3 | 3.5 |

Was 8.3 screens on mobile. Form position and page length unchanged — only the order.
Calculators verified working after the move on every page, both widths.

### Closed: mobile image trimming — NOT worth doing, do not revisit
Raymond, 2026-09-16: Squarespace image and section settings are global, so shrinking an
image for mobile also shrinks it on desktop. Doing it mobile-only from CSS is worse:
the three stacked images in section 4 are placed by Squarespace's fluid engine through
per-block rules keyed to GENERATED ids (`.fe-block-ea4e8f1eaf20cf105620 { grid-area:
19/2/30/10 }`) which change whenever the section is edited — the override would break
silently on exactly the edit that caused it.

Measured, for the record: image heights above the calculator total 2,778px (40% of the
7,029px). Section heights come from per-section inline padding and background-image
sections, NOT from anything blanket CSS can reach — three separate attempts to trim
from the bundle each made the page LONGER. Line-height from the bundle saves only
253px and was judged not worth styling the host page for.

---

## Rollback

### 1. Bad build, stubs still in place (the usual case)
The stub is permanent and points at a fixed URL, so rolling back is a repo operation —
Raymond does not touch Squarespace.

    git revert <bad-commit>        # or: git checkout v2026-09-15.1 -- components/ data/
    python3 tools/build.py
    git push

Live within ~10 minutes. **Hard-reload** to see it: an already-open page keeps the
cached bundle for up to 10 minutes (`cache-control: max-age=600`).

### 2. Loader itself is broken or unreachable — restore a page to standalone code
Every pre-migration block is preserved. Paste the file's contents back into that page's
code block and the page is self-contained again, no dependency on `embeds.bopaero.com`.

| Page(s) | Baseline file |
|---|---|
| the 3 `sf50-fractional-ownership-program-*` pages | `audit/live/block_a74472485b.html` |
| the 3 `sr22t-fractional-ownership-program-*` pages | `audit/live/block_3340ed05e7.html` |
| `/sf50-locations-with-interest` | `audit/live/block_ebb97c5628.html` |
| `/sr22t-locations-with-interest` | `audit/live/block_cdac4416d4.html` |

**These baselines carry the CORRECTED prices** (captured after the 2026-09-14 hotfix),
so restoring one does not reintroduce the understated figures. It does lose everything
after the hotfix: the share counts, the cap fix, the image fix and the styling.

### Tagging note
Annotated tags must point at the **commit**, not at another tag:
`git tag -a stable-x v2026-09-16.1^{}` — without `^{}` you get a nested tag, and
`git show <tag>:<path>` then returns nothing, which silently breaks rollback path 2.

### 3. Verify whatever you did
    python3 tools/audit_site.py          # drift vs baseline; --refresh to re-baseline

---

## Pending

### Deduplicate the shared half of the program pages — WAIT FOR TELEMETRY FIRST

Raymond asked (2026-09-17) whether the three audience variants per aircraft
(pilot / non-pilot / business) should be consolidated into one. **Recommendation:
keep all three.** Measured overlap:

| | sentences per page | shared by all three | overlap |
|---|---|---|---|
| SF50  | 32 / 35 / 36 | 15 | ~47% |
| SR22T | 35 / 38 / 36 | 18 | ~51% |

About half of each page is genuinely unique and makes a different argument: pilots get
ownership structures, experience requirements and the flight deck; non-pilots get the
"private aviation for the general public" case and cabin comfort; business gets
productivity 4:1, "time is money" and the 3,000-airports comparison. Three buyers,
three objections. Separate pages also serve Meta Ads targeting and three distinct
search intents better than one self-select page.

**The real problem is that the shared half is copy-pasted, not shared** — the 2026-09-16
copy audit needed the same sentence edited on six pages, twice over. Fix: move the
shared sections (HOW IT WORKS, the pricing intro, SAFETY) into the loader as embeds, so
they are edited once in this repo and live everywhere, exactly as the calculators are.

**Deliberately deferred**: telemetry started collecting 2026-09-16. Give it a week — if
one variant converts far better, that changes what the structure should be, and it
would be a waste to restructure the week before the data lands. Revisit alongside the
first real weekly report.



### Closed: site copy audit (2026-09-16) — all three fixed and verified

Audited all 28 live pages. **No stale prices anywhere** — the hotfix is clean. Three
contradictions found in Squarespace page copy (not our embeds), all now corrected:

1. **SF50 × 3 — "1/8th ownership"** against a calculator saying 9 total positions.
   Now "a single share equates to 175 hours available for annual scheduling" — the
   fraction dropped rather than corrected to 1/9th, so it cannot break again if the
   position count changes.
2. **SR22T × 3 — "Fifteen (15) shares are available for purchase"** collided with the
   calculator's "15 available for purchase, 14 currently remaining". Now "Fifteen (15)
   of the sixteen (16) positions are offered for sale" — "available" now belongs only
   to the calculator, which tracks the live count.
3. **`/referral-program-pilot-information` — "broken into eight (8) ownership shares"**,
   true of neither aircraft. Now "divided into multiple ownership shares", carrying no
   number at all: this page is about recruiting pilots, and every duplicated figure is
   one that can drift.

**Watch for over-deletion when replacing Squarespace copy — it happened twice here.**
The SF50 edit also removed "You may purchase as many positions…", the only prose
inviting multi-share purchase, days after the share selector shipped to serve exactly
that buyer; restored on all six as "You may purchase more than one position, up to the
number offered at the time of purchase". The referral edit removed four sentences of
the pitch, leaving the section a non-sequitur; restored. Squarespace shows no diff, so
compare before and after.

Final copy verified on all seven pages.

## SF50 calculator reads the SF50 costing (2026-10-02)

**The SF50 calculator's figures now come from the SF50 costing**, the single source
of truth Raymond edits in the private costing editor (sf50Program repo,
sf50-costing.compilotrc.workers.dev). It is the same `costing.json` the SF50 Ownership
Program Options document reads, calculated by the same `costing.js`, so a publish in
the editor moves the document and all three SF50 pages together, with no rebuild here.

- **Raymond's call: tax included**, so the calculator matches the document to the
  dollar: G3 program cost **$542,794** per share (was $544,375, tax excluded) and Annual
  Program Fee **$136,279** (was $136,178.438). The footnote now says the Program Cost
  includes estimated sales tax of {{taxRate}} (7%), varying by jurisdiction.
- `data/aircraft/sf50.json` → `costing: {program: "G3", url, lib}`. The engine shows
  the data file's figures first, then loads `costing.js` + `costing.json` from
  sf50program.bopaero.com and replaces programCost, annualProgramFee, totalShares,
  availableShares and taxRate. It re-renders the footnotes and restores the live fuel
  note (re-injecting the addendum replaces `#fuel-note`). If the costing can't load,
  the built-in figures stay and a console warning names why.
- **The data file's figures are now a FALLBACK.** `tools/sync_costing.py` (runs
  costing.js under Node, so no second implementation of the math) plus
  `.github/workflows/costing-sync.yml` (daily 12:47 UTC, before site health) keep them
  equal to the live costing, rebuild and push when they move. `--check` exits 1 when
  stale. It never touches `sharesRemaining` (sales status) and FAILS if the costing now
  offers fewer shares than are recorded as remaining.
- Verified in the testbed with three bundles: real data (correct); a WRONG fallback
  ($111,111) with the real costing URL → page showed $542,794 (live costing wins);
  wrong fallback with a broken costing URL → page showed the fallback (degrades safely).
  Rebuilt bundle byte-identical to the verified build.
- Scope: **G3 only**, the program on offer. G1/G2/G2+ get added to the calculator when
  Raymond publicly offers them.
- Freshness: GitHub Pages caches costing.json for up to 10 minutes, so the calculator
  can trail a publish by that long.

## SF50 calculator offers four programs (2026-10-02)

The SF50 calculator now lets a visitor choose the **ownership program**: **G3** (new,
8 shares, default), **G2+**, **G2** (pre-owned, 4 shares) and **G1** (pre-owned, 2 shares)
— the programs in the SF50 Ownership Program Options document.

- `data/aircraft/sf50.json` → `programs[]` (key, label, sublabel, heading, figures,
  sharesRemaining, approx, addendum, programNote), `defaultProgram`, and `addenda`
  {new, preowned}. Every figure comes from the SF50 costing per key; top-level figures
  mirror the default program (health check and older readers use them).
- **Scheduling scales with owners** (Raymond: proportional) — `usage.aircraftHours` 1,400
  / `aircraftDays` 280 divided by the program's shares: G3 175 h / 35 d, G2 & G2+ 350 /
  70, G1 700 / 140. Placeholder and input note follow.
- Pre-owned figures show **"~"** on Program Cost and the per-hour estimate (capital side
  only, like the document — the Annual Program Fee is firm). The pre-owned footnote
  replaces G3's ten-year longevity sentence with the document's planning-value and
  used-to-used refresh wording, plus each program's own note from the document.
- Engine: one `refreshProgram()` path serves the picker and the live costing; the share
  selector is rebuilt per program and keeps the visitor's count when it still fits.
  An aircraft with no `programs` (SR22T) shows no picker and is unchanged.
- `tools/sync_costing.py` now refreshes every program's fallback.
- Verified in the testbed: all four programs + switching back (figures, headings,
  scheduling, share options, footnotes, live fuel note); a wrong G1 fallback corrected
  by the live costing; phone width 2×2 with no sideways scroll; SR22T unchanged.

## Calculators update as you type; Calculate button removed (2026-10-02)

Raymond noticed the Calculate button seemed to do nothing. It nearly didn't: leaving a
field, Enter, the share count and the program picker already recalculated, so it only
mattered if a visitor typed and touched nothing else. Removed from BOTH calculators (one
engine). Results now update 200 ms after typing stops. An incomplete entry shows "-",
an out-of-range one a quiet inline line (`#input-error`) instead of the old `alert()`
pop-ups. `calc_run` telemetry fires once per settled entry (1.5 s), not per keystroke,
so the funnel stays comparable. Button CSS now targets ids, not :first/:last-child.

Also: the SF50 G3 footnote's "Program longevity … approximately ten (10) years" now
reads "The Future Value Reserve is designed to support a five-year replacement cycle,
replacing the aircraft with another new aircraft", matching the program document
(Raymond). The SF50 pages' own copy never mentioned the cycle.

## SF50 feature notes + fresher costing (2026-10-02)

- **Feature notes per program** — in-flight connectivity and Garmin Safe Return — now
  live in the SF50 costing (edited in the costing editor) and show under the cost
  figures for the selected program: ✓ included, ~ depends on the aircraft, ✕ not
  included. G1: connectivity aircraft-dependent, Safe Return not available. G2:
  connectivity required aftermarket, Safe Return aircraft-dependent (standard from
  2020 — Raymond chose a note over restricting G2 to 2020–2021). G2+ / G3: both
  included. Fallback copies (`programs[].features`, `featureLabels`) are synced by
  tools/sync_costing.py like the figures.
- **A publish must reach the calculator promptly** (Raymond). costing.js and
  costing.json are fetched with `?m=<current minute>`: GitHub Pages' CDN caches for
  10 minutes per URL, so a minute key makes the calculator at most ~1 minute behind
  the published site while staying cacheable.
- **Feature wording comes from the status** (Raymond, 2026-10-02): a separate status and
  note let a test publish show ✕ next to "aircraft-dependent". Costing v2026-10-02.3
  replaces `note` with an optional `detail`; costing.js `featureText()` gives each
  feature a `text` ("Depends on aircraft · standard from 2020") that the document and
  this calculator show. The calculator reads `text`, falling back to `note` (the old shape).
- **Annual Program Fee footnote names the reserve** (Raymond, 2026-10-03): the fee
  includes the reserve (costing annualTotal = fixed cost + management + reserve) but the
  ** footnote left it out. New programs: "the Future Value Reserve"; pre-owned: "the
  refresh reserve" (matching each addendum's * footnote). SR22T unchanged (no reserve).
- **Shares remaining + scheduling moved into the SF50 costing** (Raymond, 2026-10-04):
  costing v2026-10-04.1 holds common.aircraftHours/aircraftDays (1,400 / 280) and each
  program's sharesRemaining; costing.js derives schedulingHours/Days per share. The
  calculator takes all three from the costing when present (its own math/values stay as
  the fallback), and sync_costing.py now syncs them (it no longer refuses on
  sharesRemaining — costing.js rejects remaining > available). Verified with a test
  costing: G3 7 of 9 remaining, 1,600 h → 200 / 400 / 800 h per share.
- **SR22T calculator reads the SR22T costing** (Raymond, 2026-10-04): new repo
  `bopaero/sr22tProgram` (document + costing + editor at
  sf50-costing.compilotrc.workers.dev/sr22t) set up like the SF50. sr22t.json gets a
  `costing` block (global `SR22TCosting` — each aircraft's costing.js has its own global
  so both calculators can share a page). Program cost, fee, shares, remaining, features,
  usage.maxHours and taxRate come from the costing; the stored figures are the fallback
  (sync_costing.py now handles single-program aircraft and maxHours). Footnotes fixed to
  match the costing: the Program Cost INCLUDES 7.8% use tax (it said taxes were not
  included), and the Annual Program Fee names the Future Value Reserve. Verified with a
  test costing (13 of 16, 100 h cap, higher price) and both calculators on one page.
- **Leasing page rates from the SR22T costing** (Raymond, 2026-10-07): new loader
  embed `lease-rates` (data/lease/sr22t.json = wording + fallback). The rates are the
  SR22T costing's bridge aircraft lease terms (leaseMonthly 5,208 incl. 14 hours,
  leaseExtraHourRate 372, leaseHourlyRate 410 — Raymond confirmed the page's rates are
  current), edited in the private costing editor. Two parts (`data-part="rates"` /
  `"notes"`) replace the page's two typed text blocks so the layout (rates beside the
  photo, footnotes full-width) is unchanged; every figure, including "fourteen (14)"
  in the footnote, is filled from the costing. Matches Squarespace type by reusing its
  classes; first/last-child margins zeroed like a text block (else the grid row and the
  photo grow ~60px). sync_costing.py + costing-sync.yml now cover data/lease. The build
  writes one stub per part (`snippets/lease-rates-sr22t-{rates,notes}.html`); stub
  comments now name the component's own data dir. Registry: pages [] until pasted.
- **Private costing dashboard** `costing-hub` (Raymond, 2026-10-07) for a password-
  protected Squarespace page: one card per aircraft with the PUBLISHED costing read live
  through each aircraft's own costing.js (version, date, change note, per-program Program
  Cost / Annual Fee / shares remaining), the market check read from raw GitHub (the check
  saves with [skip ci], so the document sites' copies are stale), document/PDF links and an
  Open editor button. The editors are NOT embedded: Cloudflare Access cookies don't survive
  in a frame (Safari) and the editors send frame-ancestors 'none' on purpose.

## Conventions
- **Tags are incremental.** Raymond promotes a release to `stable-*` manually.
- **No `?v=` cache buster in stubs** — the stub text must never change, or every page
  needs re-pasting. Freshness comes from `max-age=600` + ETag.
- Verify in `tools/testbed/` with a real browser AND a screenshot; `tools/testbed/mobile.html`
  for phone width (window resizing does NOT work — innerWidth stays desktop).
