#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ssh_standings.py — Classement d'une ligue Swiss Streethockey -> YAML.

Le tableau « Classement » ne figure pas sur la page des résultats mais sur la page
« Prochains matchs » du Game Center (section « Classement », sous la liste des matchs).
Le script lit ce tableau, soit en le téléchargeant (--league), soit dans un fichier HTML
déjà enregistré (--file).

Usage :
    python ssh_standings.py --league 292                      # YAML sur la sortie standard
    python ssh_standings.py --league 292 -o equipe.md         # met à jour l'en-tête YAML d'un .md
    python ssh_standings.py --file prochains-matchs.html

Option -o : le fichier indiqué doit être un fichier Markdown (ou autre) dont l'en-tête YAML
(« front matter », délimité par deux lignes « --- ») existe déjà. Le script y REMPLACE l'entrée
« standings » et ne touche à rien d'autre (autres clés, commentaires, corps du document, fins
de ligne et BOM sont conservés). Sans en-tête YAML valide, c'est une ERREUR et le fichier n'est
pas modifié. Sans -o, le YAML est écrit sur la sortie standard, comme avant.

Messages : « [ok] » (vert) et « [erreur] » (rouge) sur stderr ; couleurs seulement si stderr est
un terminal (NO_COLOR les désactive, FORCE_COLOR les force).

Dépendances : pip install requests beautifulsoup4

Sortie (une entrée par équipe, dans l'ordre de la page, donc l'ordre du site) :
    standings:
      - position: "1"
        team: "Oberwil Rebells 1"
        games: "12"
        goalAvg: "88-24"
        points: "33"

-------------------------------------------------------------------------------
Structure HTML exploitée (vérifiée sur des pages réelles : league=292 et league=300)
-------------------------------------------------------------------------------
URL : https://www.swiss-streethockey.ch/fr/game-center/prochains-matchs/?league=N

La page contient plusieurs tableaux de classe « statsbox » : classement, meilleurs
buteurs (« statsbox topscorerbox ») et pénalités (« statsbox penaltybox »). Le classement
est le seul sans ces deux classes supplémentaires :

    <div class="statsbox">
      <div class="statsbox-head"> ... <div class="statsbox-head__leftcol">National League</div> ...
      <div class="statsbox-body">                        <- une ligne par équipe
        <div class="statsbox-body__leftcol">
          <div class="... statcol-rank">1</div>                    position
          <div class="statsbox-body__leftcol__teamname">Oberwil Rebells 1</div>
        </div>
        <div class="statsbox-body__rightcol">
          <div class="statsbox-head__gp ...">12</div>             matchs joués (GP)
          <div class="statsbox-head__g statcol-double">88 : 24</div>  buts pour : contre (G)
          <div class="statsbox-head__pts ...">33</div>            points (PTS)
        </div>
      </div>

Le tableau n'est pas paginé : il est identique sur toutes les pages de la ligue, donc
une seule page suffit. Rien de tout cela n'est une API documentée : si le site change son
HTML, les sélecteurs ci-dessous sont à adapter.
"""

import argparse
import json
import os
import re
import sys

import requests
from bs4 import BeautifulSoup

# Page « Prochains matchs » (version française). Le paramètre ?league=N choisit la ligue.
BASE_URL = "https://www.swiss-streethockey.ch/fr/game-center/prochains-matchs/"


# =============================================================================
# Messages colorés : [ok] en vert, [erreur] en rouge (couleur À L'INTÉRIEUR des crochets)
# =============================================================================

if os.name == "nt":
    os.system("")   # astuce Windows : active l'interprétation des codes ANSI dans la console


def use_color():
    """
    Couleurs seulement si stderr est un terminal, sauf variables d'environnement usuelles :
    NO_COLOR (non vide) les désactive toujours ; FORCE_COLOR (non vide) les force.
    Évite d'écrire des codes ANSI dans un fichier ou un pipe.
    """
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True
    return sys.stderr.isatty()


def tag(label, ansi_code):
    """« [label] » avec seul le texte entre crochets coloré (32 = vert, 31 = rouge)."""
    return f"[\033[{ansi_code}m{label}\033[0m]" if use_color() else f"[{label}]"


def ok(message):
    """Message de réussite sur stderr : « [ok] ... » avec « ok » en vert."""
    print(f"{tag('ok', 32)} {message}", file=sys.stderr)


def die(message):
    """Message d'erreur sur stderr : « [erreur] ... » avec « erreur » en rouge, puis code de sortie 1."""
    print(f"{tag('erreur', 31)} {message}", file=sys.stderr)
    sys.exit(1)


def text_of(el):
    """Texte complet d'un élément, espaces réduits ; chaîne vide si l'élément est absent."""
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip() if el else ""


def format_goal_avg(raw):
    """
    Convertit « 88 : 24 » (buts pour : buts contre, format du site) en « 88-24 ».
    Si le texte n'a pas la forme attendue, il est conservé tel quel et signalé sur stderr.
    """
    m = re.fullmatch(r"(\d+)\s*:\s*(\d+)", raw.strip())
    if m:
        return f"{m.group(1)}-{m.group(2)}"
    print(f"Différence de buts inattendue conservée telle quelle : {raw!r}", file=sys.stderr)
    return raw


def parse_standings(html):
    """
    Analyse une page et retourne (nom_de_la_ligue, liste de lignes du classement).
    Retourne (None, []) si le tableau de classement est introuvable.
    """
    soup = BeautifulSoup(html, "html.parser")

    # Le classement : un « statsbox » qui n'est NI le tableau des buteurs NI celui des
    # pénalités (qui portent des classes supplémentaires).
    box = soup.select_one("div.statsbox:not(.topscorerbox):not(.penaltybox)")
    if box is None:
        return None, []

    # Nom de la ligue affiché dans l'en-tête du tableau (informatif, écrit sur stderr).
    league_name = text_of(box.select_one(".statsbox-head__leftcol"))

    rows = []
    for body in box.select(".statsbox-body"):   # une ligne par équipe
        # Chaque champ est un <div> repéré par sa classe. NB : « .statsbox-head__g »
        # désigne la classe exacte « statsbox-head__g » (buts) et ne capte pas
        # « statsbox-head__gp » (matchs joués), qui est un autre nom de classe.
        row = {
            "position": text_of(body.select_one(".statcol-rank")),
            "team":     text_of(body.select_one(".statsbox-body__leftcol__teamname")),
            "games":   text_of(body.select_one(".statsbox-head__gp")),
            "goalAvg": text_of(body.select_one(".statsbox-head__g")),
            "points":   text_of(body.select_one(".statsbox-head__pts")),
        }
        # Un champ vide signale une structure inattendue : on garde la ligne (pour que le
        # problème soit visible dans la sortie) mais on prévient.
        missing = [k for k, v in row.items() if not v]
        if missing:
            print(f"Ligne incomplète (champs vides : {', '.join(missing)}) : {row}", file=sys.stderr)
        if row["goalAvg"]:
            row["goalAvg"] = format_goal_avg(row["goalAvg"])
        rows.append(row)

    return league_name, rows


def to_yaml(rows):
    """
    Écrit le YAML « à la main » (pas de dépendance à PyYAML). Chaque valeur est une chaîne
    entre guillemets doubles produite par json.dumps : une chaîne JSON est un scalaire YAML
    valide, avec échappement correct (accents conservés grâce à ensure_ascii=False).
    """
    q = lambda s: json.dumps(s, ensure_ascii=False)
    out = ["standings:"] if rows else ["standings: []"]
    for r in rows:
        out.append(f"  - position: {q(r['position'])}")
        for k in ("team", "games", "goalAvg", "points"):
            out.append(f"    {k}: {q(r[k])}")
    return "\n".join(out) + "\n"


def load_html(args):
    """Retourne le HTML de la page : fichier local (--file) ou téléchargement (--league)."""
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            return f.read()
    url = f"{BASE_URL}?league={args.league}"
    r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0 (compatible; standings-script/1.0)"})
    r.raise_for_status()           # lève une exception en cas d'erreur HTTP (404, 500, ...)
    r.encoding = "utf-8"           # la page est en UTF-8 (cf. <meta charset>) ; évite un mauvais décodage
    return r.text


# =============================================================================
# Mise à jour de l'en-tête YAML (front matter) d'un fichier Markdown (option -o)
# =============================================================================
#
# Pas de PyYAML : on travaille ligne par ligne sur le texte, pour ne modifier QUE le bloc
# « standings » et laisser tout le reste du fichier strictement identique.

KEY = "standings"
FM_OPEN = re.compile(r"^---[ \t]*$")            # 1re ligne du fichier
FM_CLOSE = re.compile(r"^(---|\.\.\.)[ \t]*$")   # fin de l'en-tête YAML (« --- » ou « ... »)
# Clé de premier niveau (colonne 0), éventuellement entre guillemets : standings:  /  "standings":
KEY_RE = re.compile(r"^(?P<key>([\"']?)" + KEY + r"\2)[ \t]*:(?P<rest>.*)$")
# Valeur « en ligne » acceptée après les deux-points : rien, [], null ou ~, + commentaire éventuel.
# Toute autre valeur (liste en ligne non vide, ancre, bloc littéral...) est refusée par prudence.
REST_OK = re.compile(r"\s*(?:\[\s*\]|null|~)?\s*(?P<comment>#.*)?")


def plan_update(path):
    """
    Lit et VALIDE le fichier cible (sans rien écrire). Retourne un « plan » (dictionnaire)
    utilisé ensuite par apply_update. Deux sortes de fichiers cibles, selon l'extension :
      - « .yaml » / « .yml » : YAML PUR. Le fichier peut ne pas exister (il sera créé). La zone
        traitée est le premier document : du début du fichier (après une éventuelle ligne « --- »)
        jusqu'à la prochaine ligne « --- » ou « ... », sinon jusqu'à la fin du fichier.
      - tout autre fichier (« .md », ...) : Markdown à en-tête YAML (« front matter ») ; il doit
        exister et commencer par une ligne « --- », l'en-tête étant refermé par « --- » ou « ... ».
    Sort en erreur (code 1, fichier intact) si :
      - le fichier est illisible ou n'est pas de l'UTF-8, ou (hors YAML pur) est introuvable ;
      - (hors YAML pur) il n'a pas d'en-tête YAML valide ;
      - la clé KEY apparaît plusieurs fois dans la zone, ou a une valeur en ligne non gérée.
    Appelé AVANT le téléchargement pour échouer vite, sans requête inutile.
    """
    pure = path.lower().endswith((".yaml", ".yml"))   # YAML pur ; sinon Markdown à en-tête
    created = False
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except FileNotFoundError:
        if not pure:
            die(f"{path} : fichier introuvable. Avec -o, un fichier Markdown doit exister et avoir "
                f"un en-tête YAML (seul un fichier .yaml/.yml peut être créé).")
        raw, created = b"", True                      # YAML pur inexistant : il sera créé
    except OSError as e:
        die(f"{path} : impossible de lire le fichier ({e.strerror or e}).")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        die(f"{path} : le fichier n'est pas de l'UTF-8. Fichier non modifié.")
 
    bom = text.startswith("\ufeff")   # marque d'ordre des octets : à restituer telle quelle
    if bom:
        text = text[1:]
 
    # Découpe en lignes EN CONSERVANT leur fin de ligne (\n, \r\n ou \r) : ''.join(lines) redonne
    # exactement le texte d'origine. (str.splitlines() couperait aussi sur d'autres séparateurs.)
    lines = re.findall(r"[^\r\n]*(?:\r\n|\n|\r)|[^\r\n]+", text)
    strip_eol = lambda l: l.rstrip("\r\n")
 
    # Fin de ligne du fichier (la 1re rencontrée), réutilisée pour les lignes écrites ;
    # « \n » si le fichier est vide ou tient sur une ligne sans retour à la ligne.
    m = re.search(r"\r\n|\n|\r", text)
    eol = m.group() if m else "\n"
 
    if pure:
        # YAML pur : zone = premier document. Une ligne « --- » en tête (début de document) est
        # sautée ; la zone s'arrête à la prochaine ligne « --- » / « ... », ou à la fin du fichier.
        start = 1 if lines and FM_OPEN.match(strip_eol(lines[0])) else 0
        close = next((i for i in range(start, len(lines)) if FM_CLOSE.match(strip_eol(lines[i]))),
                     len(lines))
    else:
        if not lines or not FM_OPEN.match(strip_eol(lines[0])):
            die(f"{path} : pas d'en-tête YAML (la 1re ligne doit être « --- »). Fichier non modifié.")
        start = 1
        close = next((i for i in range(1, len(lines)) if FM_CLOSE.match(strip_eol(lines[i]))), None)
        if close is None:
            die(f"{path} : en-tête YAML non refermé (ligne « --- » ou « ... » manquante). "
                f"Fichier non modifié.")
 
    # Recherche de la clé KEY (colonne 0) dans la zone uniquement.
    zone = "le fichier" if pure else "l'en-tête"
    hits = [(i, KEY_RE.match(strip_eol(lines[i]))) for i in range(start, close)]
    hits = [(i, m) for i, m in hits if m]
    if len(hits) > 1:
        die(f"{path} : la clé « {KEY} » apparaît {len(hits)} fois dans {zone}. "
            f"Fichier non modifié.")
    key_idx, key_match, comment = None, None, None
    if hits:
        key_idx, key_match = hits[0]
        rest = REST_OK.fullmatch(key_match.group("rest"))
        if not rest:
            die(f"{path} : la valeur en ligne de « {KEY} » n'est pas gérée "
                f"({key_match.group('rest').strip()!r}) ; supprimez-la ou mettez la liste "
                f"sur les lignes suivantes. Fichier non modifié.")
        comment = rest.group("comment")
 
    return {"path": path, "bom": bom, "lines": lines, "close": close, "eol": eol,
            "key_idx": key_idx, "key_match": key_match, "comment": comment,
            "pure": pure, "created": created}
 
def block_end(lines, key_idx, close):
    """
    Index de la DERNIÈRE ligne du bloc qui commence à la ligne de clé key_idx. Appartiennent
    au bloc les lignes suivantes indentées, ou commençant par « - » (liste non indentée) ;
    les lignes vides et les commentaires sont inclus seulement s'ils sont suivis d'une autre
    ligne du bloc (donc un commentaire placé APRÈS le bloc est conservé). Le bloc s'arrête à
    la prochaine clé de premier niveau ou à la fin de l'en-tête (index close).
    """
    end = key_idx
    for i in range(key_idx + 1, close):
        line = lines[i].rstrip("\r\n")
        if line.strip() == "" or line.lstrip().startswith("#") and not line.startswith((" ", "\t")):
            continue                                   # indécis : vide ou commentaire en colonne 0
        if line.startswith((" ", "\t", "- ")) or line == "-":
            end = i                                    # ligne du bloc
            continue
        break                                          # nouvelle clé de premier niveau
    return end

def apply_update(plan, yaml_text, count):
    """
    Remplace (ou ajoute) l'entrée KEY dans la zone YAML du fichier (en-tête Markdown ou YAML pur)
    et écrit le fichier. `yaml_text` est la sortie de to_yaml (« KEY:\n  - ... » ou « KEY: []\n »).
    """
    eol, lines, close = plan["eol"], plan["lines"], plan["close"]
 
    # Lignes du nouveau bloc. La ligne de clé d'origine est conservée (guillemets éventuels,
    # commentaire en fin de ligne) ; seule la valeur change.
    new = yaml_text.splitlines()          # le texte vient de to_yaml : séparateurs « \n » uniquement
    key_text = plan["key_match"].group("key") if plan["key_match"] else KEY
    head = f"{key_text}:" + (" []" if len(new) == 1 else "")
    if plan["comment"]:
        head += "  " + plan["comment"]
    block = [head + eol] + [l + eol for l in new[1:]]
 
    if plan["key_idx"] is None:
        # Clé absente : ajoutée à la fin de la zone. En YAML pur, la dernière ligne du fichier peut
        # ne pas se terminer par un retour à la ligne : on en ajoute un, sinon le bloc s'y collerait.
        if close > 0 and not lines[close - 1].endswith(("\n", "\r")):
            lines[close - 1] += eol
        lines[close:close] = block
        action = ("fichier créé, entrée ajoutée" if plan["created"] else
                  "ajoutée en fin de document (clé absente)" if plan["pure"] else
                  "ajoutée à la fin de l'en-tête (clé absente)")
    else:
        end = block_end(lines, plan["key_idx"], close)
        lines[plan["key_idx"]:end + 1] = block
        action = "remplacée"
 
    out = ("\ufeff" if plan["bom"] else "") + "".join(lines)
    try:
        with open(plan["path"], "w", encoding="utf-8", newline="") as f:   # newline="" : fins de ligne intactes
            f.write(out)
    except OSError as e:
        die(f"{plan['path']} : écriture impossible ({e.strerror or e}).")
    ok(f"{KEY} {action} dans {plan['path']} ({count} entrées)")

def read_page(args):
    """
    load_html avec gestion des erreurs : échec réseau ou fichier local illisible -> « [erreur] ... »
    (en rouge) et code de sortie 1, au lieu d'une trace d'exception.
    """
    try:
        return load_html(args)
    except requests.RequestException as e:   # avant OSError : RequestException en hérite
        die(f"échec du téléchargement : {e}")
    except UnicodeDecodeError:
        die(f"{args.file} : le fichier n'est pas de l'UTF-8.")
    except OSError as e:
        die(f"{args.file} : impossible de lire le fichier ({e.strerror or e}).")


def main():
    ap = argparse.ArgumentParser(description="Classement d'une ligue Swiss Streethockey -> YAML")
    # Exactement une source : une ligue à télécharger OU un fichier HTML local.
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--league", help="numéro de ligue (?league=), ex. 292")
    src.add_argument("--file", help="fichier HTML déjà enregistré de la page « Prochains matchs »")
    ap.add_argument("-o", "--output",
                    help="fichier Markdown à en-tête YAML dont l'entrée « standings » est remplacée "
                         "(erreur si pas d'en-tête YAML) ; sans -o : sortie standard")
    args = ap.parse_args()

    if args.league is not None and not args.league.strip().isdigit():
        die(f"Numéro de ligue invalide : {args.league!r}")

    # Avec -o : on valide le fichier cible AVANT tout téléchargement (échec rapide, rien n'est écrit).
    plan = plan_update(args.output) if args.output else None

    league_name, rows = parse_standings(read_page(args))
    if not rows:
        # Je n'ai pas vérifié si le site affiche le tableau quand il n'y a plus de matchs à venir.
        die("Tableau de classement introuvable (ligue inexistante, page sans classement "
                 "ou structure HTML modifiée).")
    print(f"[classement] {league_name or '?'} : {len(rows)} équipes", file=sys.stderr)

    yaml_text = to_yaml(rows)
    if plan:
        apply_update(plan, yaml_text, len(rows))   # remplace l'entrée dans le fichier .md
    else:
        sys.stdout.write(yaml_text)                # sans -o : comportement inchangé


if __name__ == "__main__":
    main()
