#!/bin/zsh
# Monthly telemetry report, run by ~/Library/LaunchAgents/com.bopaero.telemetry-report.plist (26th, 09:00).
# Claude writes the findings headlessly; the report is saved to the Team shared drive; an alert + a Reminder
# tell Raymond it is ready (or that it failed).
set -u
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
REPO="$HOME/bopaero-embeds"
MONTH="${REPORT_MONTH:-$(date +%Y-%m)}"   # REPORT_MONTH/DRY_RUN for testing
DIR="$HOME/Library/CloudStorage/GoogleDrive-raymond@bopaero.com/Shared drives/bop Aero - Team/5. Sales & Marketing/Website telemetry reports"
OUT="$DIR/program-engagement-$MONTH.html"
SCRATCH=$(mktemp -d)
mkdir -p "$DIR"

notify_fail() {
  osascript -e "display alert \"Website telemetry report FAILED\" message \"$1 See ~/Library/Logs/bopaero-telemetry-report.log\" as critical" >/dev/null
  exit 1
}

cd "$REPO" || notify_fail "Repo not found."
git pull -q || notify_fail "git pull failed."

DAYS=30
FINDINGS="$REPO/tools/telemetry_report/findings-$MONTH.html"
DRAFT="$SCRATCH/draft.html"
echo '' > "$SCRATCH/empty.html"
python3 tools/telemetry_report/build.py --days $DAYS --findings "$SCRATCH/empty.html" --out "$DRAFT" || notify_fail "Could not fetch telemetry."
PROMPT="$(cat tools/telemetry_report/MONTHLY_PROMPT.md)

DRAFT=$DRAFT
DAYS=$DAYS
FINDINGS=$FINDINGS"
HEADLINE=$(claude -p "$PROMPT" --permission-mode acceptEdits --allowedTools "Read" "Write" 2>&1 | tail -1)
[[ -s "$FINDINGS" && $(find "$FINDINGS" -mmin -60) ]] || notify_fail "Claude did not write the findings. Last line: $HEADLINE"
python3 tools/telemetry_report/build.py --days $DAYS --findings "$FINDINGS" --out "$OUT" || notify_fail "Final build failed."
HEADLINE=$(print -r -- "$HEADLINE" | tr '"\\' "''")   # quotes would break the AppleScript strings
echo "$(date) headline: $HEADLINE"

[[ -f "$OUT" && $(find "$OUT" -mmin -120) ]] || notify_fail "Claude did not produce the report."
[[ -z "${DRY_RUN:-}" ]] && git add "tools/telemetry_report/findings-$MONTH.html" && \
  git commit -qm "Telemetry findings $MONTH (monthly run)" && git pull -q --rebase && git push -q

# A Reminder so it is not forgotten, then an alert that stays on screen until dismissed.
osascript <<OSA >/dev/null
tell application "Reminders" to make new reminder with properties {name:"Read the website telemetry report ($MONTH)", body:"$HEADLINE

$OUT", due date:(current date)}
OSA
BTN=$(osascript -e "button returned of (display alert \"Website telemetry report is ready\" message \"$HEADLINE\" buttons {\"Later\", \"Open report\"} default button 2)")
[[ "$BTN" == "Open report" ]] && open "$OUT"
rm -rf "$SCRATCH"
