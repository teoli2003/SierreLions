#!/usr/bin/env bash
# Usage : ./update_db.sh [chemin/vers/teams.yaml]
cd "$(dirname "$0")" || exit 1   # les chemins relatifs supposent d'être dans scripts/

TEAMS_FILE="${1:-../data/teams.yaml}"
OUT_DIR="../data/teamsData"

ORANGE=$'\033[38;5;208m'
YELLOW=$'\033[33m'
RESET=$'\033[0m'

title() { printf '[%s%s%s]\n' "$ORANGE" "$1" "$RESET"; }
step()  { printf '[%s... %s%s]\n' "$YELLOW" "$1" "$RESET"; }

# Extraction du YAML : page|teamName|league|cup|clubs (clubs séparés par ';')
rows=$(python - "$TEAMS_FILE" <<'PY'
import sys, yaml
with open(sys.argv[1], encoding="utf-8") as f:
    teams = yaml.safe_load(f)
for t in teams:
    if t.get("league") is None:
        continue
    clubs = t.get("clubs") or []
    if isinstance(clubs, str):          # tolère une simple chaîne
        clubs = [clubs]
    print("|".join([
        str(t.get("page") or ""),
        str(t.get("teamName") or ""),
        str(t.get("league") or ""),
        str(t.get("cup") or ""),
        ";".join(clubs),
    ]))
PY
) || { echo "Impossible de lire $TEAMS_FILE" >&2; exit 1; }

while IFS='|' read -r page team league cup clubs; do
    [ -z "$page" ] && continue
    out="$OUT_DIR/$page.yaml"

    # fixtures/results : --league <league> [<cup>]
    league_args=("$league")
    [ -n "$cup" ] && league_args+=("$cup")

    title "$team"

    # Top scorers + classement : uniquement si au moins un club est défini
    if [ -n "$clubs" ]; then
        IFS=';' read -ra club_list <<< "$clubs"

        step "top scorers"
        # --club "A" "B" "C" : une seule option, tous les clubs à la suite
        python ./topscorer-extractor/ssh_topscorers.py --league "$league" --dedupe --club "${club_list[@]}" -o "$out"
        step "standings"
        python ./standings-extractor/ssh_standings.py --league "$league" -o "$out"
    fi

    step "fixtures"
    python ./fixture-extractor/ssh_fixtures.py --league "${league_args[@]}" --team "$team" -o "$out"

    step "previous results"
    python ./result-extractor/ssh_results.py --league "${league_args[@]}" --team "$team" -o "$out"
done <<< "$rows"
