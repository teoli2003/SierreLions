#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ssh_topscorers.py — Classement des buteurs (« topScorers ») d'un club, Swiss Streethockey -> YAML.

Le script lit la page « Topscorer » du Game Center, qui liste TOUS les joueurs d'une ligue
(contrairement à la section « Meilleurs buteurs » de la page « Prochains matchs », limitée
à 10 lignes), soit en la téléchargeant (--league), soit dans un fichier HTML déjà
enregistré (--file), et ne garde que les joueurs du club demandé.

Usage :
    python ssh_topscorers.py --league 292 --club "Oberwil Rebells"            # YAML sur stdout
    python ssh_topscorers.py --league 292 --club "Oberwil Rebells" -o equipe.md
    python ssh_topscorers.py --league 292 --club "Oberwil Rebells" "SV Gals"   # plusieurs clubs : « OU »
    python ssh_topscorers.py --file topscorer.html --club "SV Gals"

Option -o : le fichier indiqué doit être un fichier Markdown (ou autre) dont l'en-tête YAML
(« front matter », délimité par deux lignes « --- ») existe déjà. Le script y REMPLACE l'entrée
« topScorers » et ne touche à rien d'autre (autres clés, commentaires, corps du document,
fins de ligne et BOM sont conservés). Sans en-tête YAML valide, c'est une ERREUR et le fichier
n'est pas modifié. Sans -o, le YAML est écrit sur la sortie standard, comme avant.

Messages : « [ok] » (vert) et « [erreur] » (rouge) sur stderr ; couleurs seulement si stderr est
un terminal (NO_COLOR les désactive, FORCE_COLOR les force).

Dépendances : pip install requests beautifulsoup4

Sortie (dans l'ordre du site, donc par points décroissants) :
    topScorers:
      - name: "Mario Paulik"
        games: "13"
        goals: "26"
        assists: "25"
        points: "51"

-------------------------------------------------------------------------------
Structure HTML exploitée (vérifiée sur une page réelle : topscorer/?league=292)
-------------------------------------------------------------------------------
URL : https://www.swiss-streethockey.ch/fr/game-center/topscorer/?league=N

Le tableau est un « statsbox » portant en plus la classe « topscorerbox » :

    <div class="statsbox topscorerbox">
      <div class="statsbox-head"> ... en-têtes GP, G, A, PTS ... </div>
      <div class="statsbox-body">                        <- une ligne par joueur
        <div class="statsbox-body__leftcol">
          <div class="... statcol-rank">1</div>                       position (non utilisée)
          <div class="statsbox-body__leftcol__playername ...">Mario Paulik
              <div class="scorer-team-mobile">Sierre Lions</div></div>   nom (+ club, version mobile)
          <div class="statsbox-body__leftcol__teamname ...">Sierre Lions</div>   club
        </div>
        <div class="statsbox-body__rightcol">
          <div class="statsbox-head__gp ...">13</div>    matchs joués (GP)
          <div class="statsbox-head__g ...">26</div>     buts (G)
          <div class="statsbox-head__a ...">25</div>     passes décisives (A)
          <div class="statsbox-head__pts ...">51</div>   points (PTS)
        </div>
      </div>

Sur la page examinée (178 lignes), il n'y a pas de pagination : tout tient sur une page.
Rien de tout cela n'est une API documentée : si le site change son HTML, les sélecteurs
ci-dessous sont à adapter.
"""

import argparse
import json
import os
import re
import sys
import unicodedata

import requests
from bs4 import BeautifulSoup

# Page « Topscorer » (version française). Le paramètre ?league=N choisit la ligue.
BASE_URL = "https://www.swiss-streethockey.ch/fr/game-center/topscorer/"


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


# =============================================================================
# Utilitaires de texte
# =============================================================================

def norm_club(s):
    """
    Normalise un nom de club pour la COMPARAISON (jamais pour l'affichage) : sans accents,
    en minuscules, avec les tirets remplacés par des espaces et les espaces réduits.

    Le remplacement des tirets est nécessaire : sur cette page, le club est écrit
    « SHC Bulldozers Kernenried Zauggenried » ou « SHC Bonstetten Wettswil » (sans tiret)
    alors que le classement et les matchs écrivent « SHC Bulldozers Kernenried-Zauggenried 1 »
    ou « SHC Bonstetten-Wettswil 1 ». De même « SHC La Chaux de Fonds » (ici) et
    « SHC La Chaux-de-Fonds 1 » (matchs).
    """
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))   # retire les accents
    s = s.replace("-", " ")
    return re.sub(r"\s+", " ", s).strip().casefold()


def text_of(el):
    """Texte complet d'un élément, espaces réduits ; chaîne vide si l'élément est absent."""
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip() if el else ""


def own_text(el):
    """
    Texte DIRECT d'un élément, sans celui de ses enfants. Nécessaire pour le nom du joueur :
    son <div> contient aussi un <div class="scorer-team-mobile"> avec le nom du club, qu'un
    simple get_text() collerait au nom. Les espaces superflus sont retirés : la page contient
    par exemple « Ethan  Jeannert-Grosjean » (double espace) ou « Zbysek Kastner » suivi d'un
    espace final.
    """
    if el is None:
        return ""
    return re.sub(r"\s+", " ", "".join(el.find_all(string=True, recursive=False))).strip()


# =============================================================================
# Analyse de la page
# =============================================================================

def parse_scorers(html):
    """
    Analyse une page et retourne (players, has_pagination) :
      - players : liste de TOUS les joueurs du tableau, dans l'ordre de la page (chacun :
                  dictionnaire name, club, games, goals, assists, points), ou None si le
                  tableau est introuvable ;
      - has_pagination : True si la page contient un bloc de pagination (non géré ici).
    """
    soup = BeautifulSoup(html, "html.parser")

    # Le tableau des buteurs : « statsbox » portant la classe supplémentaire « topscorerbox ».
    box = soup.select_one("div.statsbox.topscorerbox")
    if box is None:
        return None, False

    players = []
    # On ne lit que les lignes « statsbox-body » : l'en-tête (« statsbox-head ») est ainsi
    # ignoré. C'est utile car dans l'en-tête la colonne « A » porte, sauf erreur de ma part,
    # la même classe que « G » (« statsbox-head__g »), alors que les lignes de données
    # utilisent « statsbox-head__a » pour les passes.
    for body in box.select(".statsbox-body"):
        # Chaque champ est un <div> repéré par sa classe. NB : « .statsbox-head__g » désigne
        # la classe exacte « statsbox-head__g » (buts) et ne capte pas « statsbox-head__gp »
        # (matchs joués) : ce sont deux noms de classe différents.
        row = {
            "name":    own_text(body.select_one(".statsbox-body__leftcol__playername")),
            "club":    text_of(body.select_one(".statsbox-body__leftcol__teamname")),
            "games":   text_of(body.select_one(".statsbox-head__gp")),
            "goals":   text_of(body.select_one(".statsbox-head__g")),
            "assists": text_of(body.select_one(".statsbox-head__a")),
            "points":  text_of(body.select_one(".statsbox-head__pts")),
        }
        # Un champ vide signale une structure inattendue : on garde la ligne (pour que le
        # problème soit visible dans la sortie) mais on prévient.
        missing = [k for k, v in row.items() if not v]
        if missing:
            print(f"Ligne incomplète (champs vides : {', '.join(missing)}) : {row}", file=sys.stderr)
        players.append(row)

    return players, soup.select_one(".paginavigation") is not None


def filter_club(players, clubs, partial):
    """
    Ne garde que les joueurs d'AU MOINS UN des clubs demandés (« OU » : `clubs` est une liste).
    Comparaison sur les noms normalisés (cf. norm_club) : égalité exacte par défaut,
    sous-chaîne avec --partial.

    Le champ « club » de la page désigne le CLUB, pas l'équipe : « Oberwil Rebells » regroupe
    les joueurs des équipes 1 et 2, et la page ne permet pas de les distinguer. Un numéro
    d'équipe (« Oberwil Rebells 1 ») ne correspond donc à rien — mais on ne le retire pas
    automatiquement, car certains noms de club se terminent par un nombre
    (« SHC Belpa 1107 »).
    """
    targets = [norm_club(c) for c in clubs]
    if partial:
        return [p for p in players if any(t in norm_club(p["club"]) for t in targets)]
    return [p for p in players if norm_club(p["club"]) in targets]


def row_key(p):
    """Identité complète d'une ligne (sert à détecter ou retirer les lignes identiques)."""
    return (p["name"], p["club"], p["games"], p["goals"], p["assists"], p["points"])


def find_duplicates(players):
    """Retourne les noms des joueurs dont une ligne identique (mêmes valeurs partout) est répétée."""
    seen, dups = set(), []
    for p in players:
        k = row_key(p)
        if k in seen and p["name"] not in dups:
            dups.append(p["name"])
        seen.add(k)
    return dups


def drop_duplicates(players):
    """Retire les lignes strictement identiques (garde la première occurrence, ordre conservé)."""
    seen, out = set(), []
    for p in players:
        k = row_key(p)
        if k not in seen:
            seen.add(k)
            out.append(p)
    return out


# =============================================================================
# Mise en forme
# =============================================================================

def to_yaml(players):
    """
    Écrit le YAML « à la main » (pas de dépendance à PyYAML). Chaque valeur est une chaîne
    entre guillemets doubles produite par json.dumps : une chaîne JSON est un scalaire YAML
    valide, avec échappement correct (accents conservés grâce à ensure_ascii=False).
    """
    q = lambda s: json.dumps(s, ensure_ascii=False)
    out = ["topScorers:"] if players else ["topScorers: []"]
    for p in players:
        out.append(f"  - name: {q(p['name'])}")
        for k in ("games", "goals", "assists", "points"):
            out.append(f"    {k}: {q(p[k])}")
    return "\n".join(out) + "\n"


# =============================================================================
# Mise à jour de l'en-tête YAML (front matter) d'un fichier Markdown (option -o)
# =============================================================================
#
# Pas de PyYAML : on travaille ligne par ligne sur le texte, pour ne modifier QUE le bloc
# « topScorers » et laisser tout le reste du fichier strictement identique.

KEY = "topScorers"
FM_OPEN = re.compile(r"^---[ \t]*$")            # 1re ligne du fichier
FM_CLOSE = re.compile(r"^(---|\.\.\.)[ \t]*$")   # fin de l'en-tête YAML (« --- » ou « ... »)
# Clé de premier niveau (colonne 0), éventuellement entre guillemets : topScorers:  /  "topScorers":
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
 

# =============================================================================
# Orchestration
# =============================================================================

def load_html(args):
    """Retourne le HTML de la page : fichier local (--file) ou téléchargement (--league)."""
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            return f.read()
    url = f"{BASE_URL}?league={args.league}"
    r = requests.get(url, timeout=30,
                     headers={"User-Agent": "Mozilla/5.0 (compatible; topscorers-script/1.0)"})
    r.raise_for_status()           # lève une exception en cas d'erreur HTTP (404, 500, ...)
    r.encoding = "utf-8"           # la page est en UTF-8 (cf. <meta charset>) ; évite un mauvais décodage des accents
    return r.text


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
    ap = argparse.ArgumentParser(description="Buteurs d'un club Swiss Streethockey -> YAML")
    # Exactement une source : une ligue à télécharger OU un fichier HTML local.
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--league", help="numéro de ligue (?league=), ex. 292")
    src.add_argument("--file", help="fichier HTML déjà enregistré de la page « Topscorer »")
    ap.add_argument("--club", required=True, nargs="+", metavar="CLUB",
                    help='nom du CLUB (sans numéro d\'équipe), ex. "Oberwil Rebells" ; '
                         'plusieurs noms possibles (--club "A" "B") : un joueur est gardé '
                         's\'il appartient à l\'un d\'eux (« OU »)')
    ap.add_argument("--partial", action="store_true",
                    help="correspondance par sous-chaîne au lieu de l'égalité exacte")
    ap.add_argument("--dedupe", action="store_true",
                    help="retire les lignes strictement identiques (même nom et mêmes statistiques)")
    ap.add_argument("-o", "--output",
                    help="fichier Markdown à en-tête YAML dont l'entrée « topScorers » est remplacée "
                         "(erreur si pas d'en-tête YAML) ; sans -o : sortie standard")
    args = ap.parse_args()

    if args.league is not None and not args.league.strip().isdigit():
        die(f"Numéro de ligue invalide : {args.league!r}")

    # Avec -o : on valide le fichier cible AVANT tout téléchargement (échec rapide, rien n'est écrit).
    plan = plan_update(args.output) if args.output else None

    players, has_pagination = parse_scorers(read_page(args))
    if players is None:
        die("Tableau des buteurs introuvable (ligue inexistante, page sans ce tableau ou "
                 "structure HTML modifiée).")
    if has_pagination:
        # Aucune pagination sur la page examinée ; si le site en ajoute, seule la page lue l'est ici.
        print("Attention : un bloc de pagination est présent ; seule la page lue est traitée, "
              "le résultat peut être incomplet.", file=sys.stderr)

    selected = filter_club(players, args.club, args.partial)
    clubs_label = " » ou « ".join(args.club)
    print(f"[buteurs] {len(players)} joueurs sur la page, {len(selected)} pour « {clubs_label} »",
          file=sys.stderr)

    # Lignes strictement identiques : la page en contient (ex. deux fois « Jan Pavlík » avec les
    # mêmes statistiques). J'ignore si c'est un doublon de saisie du site ou deux joueurs
    # homonymes ; par défaut elles sont conservées, et signalées.
    dups = find_duplicates(selected)
    if dups:
        if args.dedupe:
            selected = drop_duplicates(selected)
            print("Lignes identiques retirées (--dedupe) : " + "; ".join(dups), file=sys.stderr)
        else:
            print("Attention : lignes strictement identiques conservées (utiliser --dedupe pour "
                  "les retirer) : " + "; ".join(dups), file=sys.stderr)

    if not selected:
        # Résultat légitime (aucun joueur du club dans la ligue) OU faute de frappe :
        # on liste les clubs présents pour permettre de les distinguer.
        clubs = sorted({p["club"] for p in players})
        print("Aucun joueur de ce(s) club(s). Clubs présents dans le tableau : " + "; ".join(clubs),
              file=sys.stderr)

    yaml_text = to_yaml(selected)
    if plan:
        apply_update(plan, yaml_text, len(selected))   # remplace l'entrée dans le fichier .md
    else:
        sys.stdout.write(yaml_text)                    # sans -o : comportement inchangé


if __name__ == "__main__":
    main()
