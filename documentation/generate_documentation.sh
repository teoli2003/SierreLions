#!/usr/bin/env bash
set -euo pipefail

# Horodatage pour numéro de version
VERSION_DATE="$(date '+%Y-%m-%d %H:%M')"

# Ajout au centre du footer
VERSION_CSS="/tmp/sl-version.css"
cat <<EOF > "$VERSION_CSS"
@page {
    @bottom-center {
        content: "Version : $VERSION_DATE";
        font-family: var(--sl-font-body);
        font-size: 7.5pt;
        color: var(--sl-muted);
        padding-top: 4pt;
    }
}
EOF

# Se placer dans le répertoire du script (/documentation/) quel que soit le dossier d'appel
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

INPUT_FILES=("intro.md" "news.md" "amicaux.md" "gallery.md" "sponsors.md" "teams.md" "annexe_git.md" "annexe_markdown.md")
CSS_FILE="pdf-style.css"
OUTPUT_PDF="maintenance.pdf"

for file in "${INPUT_FILES[@]}"; do
    if [[ ! -f "$file" ]]; then
        echo "Erreur : fichier introuvable : $SCRIPT_DIR/$file" >&2
        exit 1
    fi
done

if [[ ! -f "$CSS_FILE" ]]; then
    echo "Erreur : feuille de style introuvable : $SCRIPT_DIR/$CSS_FILE" >&2
    exit 1
fi

for cmd in pandoc weasyprint; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "Erreur : commande requise introuvable : $cmd" >&2
        exit 1
    fi
done

echo "Génération de $SCRIPT_DIR/$OUTPUT_PDF (version $VERSION_DATE) via Pandoc + WeasyPrint..."

pandoc -f markdown "${INPUT_FILES[@]}" -o "$OUTPUT_PDF" \
  --pdf-engine=weasyprint \
  --syntax-highlighting=pygments \
  --css "$CSS_FILE" \
  --css "$VERSION_CSS" \
  --standalone \
  --metadata title="Guide de publication – Sierre Lions" \
  --metadata version="$VERSION_DATE" \
  --metadata lang=fr \
  --metadata toc-title="Table des matières" \
  --toc \
  --toc-depth=3

echo "PDF généré avec succès : $SCRIPT_DIR/$OUTPUT_PDF"
