You are writing the findings for the monthly bop Aero "Program Page Engagement" report.
Read tools/telemetry_report/template.html (NAMES lists the pages; the first six are the calculator pages) and the
most recent tools/telemetry_report/findings-*.html for the house style.

The draft report is at $DRAFT. Its `var DATA = {...}` holds `metrics` (this period, $DAYS days) and `prev` (the
$DAYS days before), per page, per view (phone/desktop), as event counts.

Write $FINDINGS: exactly five findings in the same markup as the previous month's file. Lead with what changed
and what Raymond could act on. Compare with the previous period. Flag small samples. Plain, direct sentences; no
em-dash asides. Every number must come from DATA; check your arithmetic.
Known context: calculator results sit behind a short contact form since 2026-10-16 (calc_run still counts while
locked); "form_reached" = the enquiry form came into view, not a form sent; desktop non-pilot pages have had very
low scroll rates (likely bounces/bots).

Then reply with exactly one line: the single most important finding in under 120 characters. Nothing else.
