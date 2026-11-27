You are writing the findings for the monthly bop Aero "Program Page Engagement" report.
Read tools/telemetry_report/template.html (NAMES lists the pages; the first six are the calculator pages) and the
most recent tools/telemetry_report/findings-*.html for the house style.

The draft report is at $DRAFT. Its `var DATA = {...}` holds `metrics` (this period, $DAYS days) and `prev` (the
$DAYS days before), per page, per view (phone/desktop), as event counts.

Write $FINDINGS: exactly five findings in the same markup as the previous month's file. Lead with what changed
and what Raymond could act on. Compare with the previous period. Flag small samples. Plain, direct sentences; no
em-dash asides. Every number must come from DATA; check your arithmetic.
Known context: calculator results sit behind a short contact form since 2026-10-16 (calc_run still counts while
locked); since 2026-11-27 "gate_blocked" = a visit whose calculation hit that form (once per visit), "gate_sent" = a new
sign-up through it, "gate_returning" = a returning visitor unlocked by email. Report the sign-up rate gate_sent/gate_blocked;
Raymond plans to compare it before and after a "partial reveal" change. "bot_visits" (from 2026-11-27) = self-declared automated browsers, kept out of all other counts; say how
many there were and whether the desktop non-pilot scroll gap closed. "form_reached" = the enquiry form came into view, not a form sent; desktop non-pilot pages have had very
low scroll rates (likely bounces/bots).

Then reply with exactly one line: the single most important finding in under 120 characters. Nothing else.
