#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ssh_results.py — Résultats passés d'une équipe (Swiss Streethockey) au format YAML.

Le script interroge le « Game Center » de https://www.swiss-streethockey.ch, pour
UNE ou PLUSIEURS ligues (championnat, coupe, ...), garde les matchs terminés de
l'équipe demandée, et écrit une liste YAML triée du plus récent au plus ancien.

Usage :
    python ssh_results.py --league 292 300 --team "Oberwil Rebells 1"             # YAML sur stdout
    python ssh_results.py --league 292 300 --team "Oberwil Rebells 1" -o equipe.md
    python ssh_results.py --league 292 --league 300 --team "Oberwil Rebells 1"
    python ssh_results.py --league 292,300 --team "Oberwil Rebells 1"
        (les écritures de --league sont équivalentes)

Champ « date » : « JJ.MM.AAAA HH:MM » si le site indique l'heure, « JJ.MM.AAAA » sinon.

Option -o : le fichier indiqué doit être un fichier Markdown (ou autre) dont l'en-tête YAML
(« front matter », délimité par deux lignes « --- ») existe déjà. Le script y met à jour
l'entrée « results » et ne touche à rien d'autre (autres clés, commentaires, corps du
document, fins de ligne et BOM sont conservés). Sans en-tête YAML valide, c'est une ERREUR et
le fichier n'est pas modifié. Sans -o, le YAML est écrit sur la sortie standard, comme avant.

Mise à jour de « results » avec -o :
  - les anciennes entrées de type « cup » ou « championship » sont remplacées par celles du site ;
  - les anciennes entrées d'un AUTRE type (amical, tournoi, ...) sont CONSERVÉES et fusionnées
    avec les nouvelles, dans le même ordre que la sortie standard (du plus récent au plus ancien).
Attention : seules les ligues passées dans --league sont relues. Lancer le script avec TOUTES
les ligues voulues (championnat ET coupe), sinon les anciennes entrées de la ligue omise sont
supprimées sans être remplacées.

Messages : « [ok] » (vert) et « [erreur] » (rouge) sur stderr ; couleurs seulement si stderr est
un terminal (NO_COLOR les désactive, FORCE_COLOR les force).

Dépendances : pip install requests beautifulsoup4

-------------------------------------------------------------------------------
Structure HTML exploitée (vérifiée sur des pages réelles : league=292 et league=300)
-------------------------------------------------------------------------------
Chaque match est un lien <a class="resultbox-small-link" href="...?spielnr=NNNN"> ; le numéro
de match « spielnr » de cette URL est écrit dans le champ « gameNr » de chaque entrée :

    .resultbox-small__item--date       "09.10.2026 20:00" (l'heure peut manquer)
    .resultbox-small__item--league     "National League" / "Coupe Suisse"
    .resultbox-small__item--teamhome   "SV Gals 1" + <div> imbriqué (score « mobile »)
    .resultbox-small__item--teamguest  idem pour l'équipe visiteuse
    .resultbox-small__score > span x2  score domicile, score visiteur
    .resultbox-small__status           "terminé" (+ <span>n.V.</span> si prolongation)

La pagination (si elle existe) est un bloc :
    <div class="paginavigation"> ... <a href="?league=292&start=40"> ... </div>
avec un décalage « start » (offset). Les pages de coupe (league=300) vues jusqu'ici
n'ont PAS de pagination : tout tient sur une seule page. Le script gère les deux cas.

Rien de tout cela n'est une API documentée : si le site change son HTML, les
sélecteurs ci-dessous sont à adapter.
"""

import argparse
import json
import os
import re
import sys
import time
import unicodedata
from datetime import datetime
from urllib.parse import parse_qs, urlparse

import requests
from bs4 import BeautifulSoup

# Page « Tous les résultats » (version française). Le paramètre ?league=N choisit la ligue.
BASE_URL = "https://www.swiss-streethockey.ch/fr/game-center/alle-ergebnisse/"

# Suffixe ajouté au score quand le match s'est terminé après prolongation (« n.V. » =
# « nach Verlängerung » dans le HTML du site). Demandé : « (a. p.) » = après prolongation.
OVERTIME_SUFFIX = " (a. p.)"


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

def norm(s):
    """
    Normalise une chaîne pour la COMPARAISON (jamais pour l'affichage) :
    supprime les accents, réduit les espaces, passe en minuscules (casefold).
    Ainsi « SHC Brügg » et « shc  brugg » sont considérés identiques.
    """
    s = unicodedata.normalize("NFKD", s)                  # sépare lettres et accents
    s = "".join(c for c in s if not unicodedata.combining(c))  # retire les accents
    return re.sub(r"\s+", " ", s).strip().casefold()


def own_text(el):
    """
    Texte DIRECT d'un élément, sans celui de ses enfants.

    Nécessaire pour les noms d'équipes : le HTML est de la forme
        <div class="...teamhome">SV Gals 1<div class="result-home-mobile">9</div></div>
    et un simple get_text() donnerait « SV Gals 19 » (le score mobile collé au nom).
    """
    return re.sub(r"\s+", " ", "".join(el.find_all(string=True, recursive=False))).strip()


def parse_date(s):
    """
    Convertit « 09.10.2026 20:00 » (ou « 09.10.2026 » sans heure) en (datetime, has_time).
    has_time vaut False si le site n'indique pas d'heure (le datetime est alors à 00:00,
    valeur de repli qui ne doit PAS être écrite dans la sortie).
    """
    for fmt, has_time in (("%d.%m.%Y %H:%M", True), ("%d.%m.%Y", False)):
        try:
            return datetime.strptime(s.strip(), fmt), has_time
        except ValueError:
            pass
    raise ValueError(f"date illisible : {s!r}")


# =============================================================================
# Analyse d'UNE page HTML
# =============================================================================

def parse_page(html):
    """
    Analyse une page de résultats.

    Retourne un triplet (games, n_boxes, soup) :
      - games   : liste des matchs TERMINÉS (dictionnaires, voir ci-dessous) ;
      - n_boxes : nombre total de blocs de match sur la page, terminés ou non
                  (sert à estimer la taille de page pour la pagination) ;
      - soup    : l'arbre HTML, réutilisé pour lire la pagination.
    """
    soup = BeautifulSoup(html, "html.parser")
    boxes = soup.select("a.resultbox-small-link")
    games = []

    for a in boxes:
        # --- Extraction des champs bruts d'un bloc de match ---------------------
        try:
            dt, has_time = parse_date(
                a.select_one(".resultbox-small__item--date").get_text(" ", strip=True))
            home = own_text(a.select_one(".resultbox-small__item--teamhome"))
            away = own_text(a.select_one(".resultbox-small__item--teamguest"))
            # Les deux <span> directs de .resultbox-small__score : domicile puis visiteur.
            scores = [s.get_text(strip=True) for s in a.select(".resultbox-small__score > span")]
            status_el = a.select_one(".resultbox-small__status")
        except (AttributeError, ValueError):
            # select_one() a renvoyé None : le bloc n'a pas la structure attendue.
            print("Bloc de match inattendu ignoré :", a.get("href"), file=sys.stderr)
            continue

        # Statut : texte direct (« terminé ») ; les <span> enfants portent les
        # annotations éventuelles (« n.V. » pour une prolongation).
        status = own_text(status_el) if status_el else ""
        extra = " ".join(s.get_text(strip=True) for s in status_el.find_all("span")) if status_el else ""

        # --- Filtrage : on ne garde que les matchs réellement terminés ----------
        # (a) pas de score numérique à deux valeurs -> match à venir : ignoré sans bruit.
        if len(scores) != 2 or not all(x.isdigit() for x in scores):
            continue
        # (b) score présent mais statut autre que « terminé » (en cours, reporté, ...) :
        #     ignoré, mais signalé, car je ne connais pas tous les statuts possibles du site.
        if not norm(status).startswith("termin"):
            print(f"Match ignoré (statut {status!r}) : {home} - {away} le {dt:%d.%m.%Y}",
                  file=sys.stderr)
            continue

        # Libellé de ligue (« National League », « Coupe Suisse », ...) : sert à typer le match.
        league_el = a.select_one(".resultbox-small__item--league")
        # Numéro de match unique du site (?spielnr=...) : clé de dédoublonnage ET champ « gameNr ».
        spielnr = parse_qs(urlparse(a.get("href", "")).query).get("spielnr", [None])[0]
        if not spielnr:
            print(f"Numéro de match (spielnr) introuvable : {home} - {away} le {dt:%d.%m.%Y} "
                  f"(champ gameNr vide).", file=sys.stderr)

        games.append({
            "id": spielnr or (dt, home, away),   # repli si l'URL n'a pas de spielnr
            "gameNr": spielnr or "",             # numéro de match du site (chaîne ; vide si absent)
            "dt": dt,
            "has_time": has_time,                # False si le site n'affiche pas d'heure
            "home": home,
            "away": away,
            "gh": int(scores[0]),                # buts de l'équipe à domicile
            "ga": int(scores[1]),                # buts de l'équipe visiteuse
            "extra": extra,                      # ex. « n.V. » ou chaîne vide
            "league": league_el.get_text(" ", strip=True) if league_el else "",
        })

    return games, len(boxes), soup


def pagination_info(soup):
    """
    Lit le bloc de pagination d'une page.

    Retourne (starts, label) :
      - starts : ensemble des offsets « start=N » présents dans les liens
                 (précédent / suivant) ; vide s'il n'y a pas de pagination ;
      - label  : numéro de page affiché (« Seite 2 » -> 2), ou None.
    """
    nav = soup.select_one(".paginavigation")
    if not nav:
        return set(), None  # pas de pagination (cas des pages de coupe vues jusqu'ici)

    starts = set()
    for a in nav.select("a[href]"):
        q = parse_qs(urlparse(a["href"]).query)   # href du type "?league=292&start=40"
        if "start" in q and q["start"][0].isdigit():
            starts.add(int(q["start"][0]))

    # Le numéro de page est dans un <li> sans classe « navchevron » (ex. <span>Seite 2</span>).
    label = None
    for li in nav.select("li:not(.navchevron)"):
        m = re.search(r"\d+", li.get_text())
        if m:
            label = int(m.group())
    return starts, label


# =============================================================================
# Parcours de TOUTES les pages d'UNE ligue
# =============================================================================

def crawl_league(league, max_pages, delay, fetch):
    """
    Télécharge toutes les pages d'une ligue et retourne la liste de ses matchs terminés.

    Particularité importante : l'URL SANS paramètre « start » n'affiche pas
    forcément la page 1 (observé : elle affichait « Seite 2 » pour league=292).
    On part donc de cette URL, puis on suit TOUS les liens de pagination « start=N »
    (vers l'avant ET vers l'arrière) jusqu'à épuisement — parcours en largeur.

    `fetch(url)` est la fonction de téléchargement (injectable pour les tests).
    """
    visited = set()   # offsets déjà traités (None = URL sans paramètre start)
    queue = [None]    # offsets à visiter ; None = URL de base, sans « start »
    games = []
    fetched = 0       # garde-fou : nombre de pages téléchargées

    while queue and fetched < max_pages:
        start = queue.pop(0)
        if start in visited:
            continue
        visited.add(start)

        # Construction de l'URL : ?league=N[&start=M]
        url = f"{BASE_URL}?league={league}" + (f"&start={start}" if start is not None else "")
        r = fetch(url)
        r.raise_for_status()   # lève une exception en cas d'erreur HTTP (404, 500, ...)
        fetched += 1

        page_games, n_boxes, soup = parse_page(r.text)
        print(f"[page] {url} -> {n_boxes} matchs, {len(page_games)} terminés", file=sys.stderr)

        if n_boxes == 0:
            # Page vide : au-delà de la dernière page. On n'en suit pas les liens
            # (évite de boucler indéfiniment si le site renvoie toujours des liens).
            continue

        starts, label = pagination_info(soup)

        # La page par défaut (sans start) est en fait une page numérotée : on déduit son
        # offset (numéro-1) × taille de page, et on le marque « visité » pour ne pas
        # la télécharger une seconde fois. (Sans conséquence si l'estimation est fausse :
        # les doublons sont éliminés plus loin.)
        if start is None and label:
            visited.add((label - 1) * n_boxes)

        # On met en file d'attente les offsets découverts, pas encore vus ni déjà prévus.
        queue.extend(sorted(s for s in starts if s not in visited and s not in queue))

        games.extend(page_games)
        time.sleep(delay)   # politesse envers le serveur

    return games


# =============================================================================
# Classification et mise en forme
# =============================================================================

def match_type(league_label):
    """
    Déduit le champ « type » du libellé de ligue affiché sur le site.
      « Coupe Suisse », « Coupe U12 », ... -> "cup"       (vérifié sur league=300)
      libellé contenant « playoff »         -> "playoff"   (NON vérifié : je n'ai pas
                                                            vu de page de playoffs)
      tout le reste                         -> "championship"
    """
    l = norm(league_label)
    if "coupe" in l or "cup" in l or "pokal" in l:
        return "cup"
    if "playoff" in l or "play-off" in l:
        return "playoff"
    return "championship"


def format_score(home_goals, away_goals, extra, warned):
    """
    Construit la chaîne de score « 5 — 4 » (ordre du site : domicile — visiteur).
    Si le match s'est terminé après prolongation (« n.V. »), ajoute « (a. p.) ».
    Toute autre annotation inconnue est signalée sur stderr (une seule fois) et
    n'est PAS ajoutée au score : je ne connais pas sa signification.
    """
    score = f"{home_goals} — {away_goals}"
    e = norm(extra)
    if e == "n.v.":
        score += OVERTIME_SUFFIX
    elif e and e not in warned:
        warned.add(e)
        print(f"Annotation de statut inconnue ignorée dans le score : {extra!r}", file=sys.stderr)
    return score


def row_lines(r):
    """
    Lignes YAML d'UNE entrée (même format pour la sortie standard et pour le fichier -o). Chaque
    valeur est une chaîne entre guillemets doubles produite par json.dumps : une chaîne JSON est
    un scalaire YAML valide, avec échappement correct (accents conservés grâce à ensure_ascii=False).
    """
    q = lambda s: json.dumps(s, ensure_ascii=False)
    out = [f"  - date: {q(r['date'])}"]
    for k in ("opponent", "venueType", "type", "score", "result", "gameNr"):
        out.append(f"    {k}: {q(r[k])}")
    return out


def to_yaml(rows):
    """
    Écrit les lignes au format YAML « à la main » (pas de dépendance à PyYAML).
    Chaque valeur est une chaîne entre guillemets doubles, produite par json.dumps :
    une chaîne JSON est un scalaire YAML valide, avec échappement correct des
    caractères spéciaux (guillemets, accents conservés grâce à ensure_ascii=False).
    """
    out = ["results:"] if rows else ["results: []"]
    for r in rows:
        out.extend(row_lines(r))
    return "\n".join(out) + "\n"


# =============================================================================
# Mise à jour de l'en-tête YAML (front matter) d'un fichier Markdown (option -o)
# =============================================================================
#
# Pas de PyYAML : on travaille ligne par ligne sur le texte, pour ne modifier QUE le bloc
# « results » et laisser tout le reste du fichier strictement identique.
#
# Particularité de ce script : l'entrée « results » n'est pas simplement remplacée.
#   - les anciennes entrées de type « cup » ou « championship » sont REMPLACÉES par celles
#     que le site vient de fournir (ce sont les types que ce script gère) ;
#   - les anciennes entrées d'un AUTRE type (amical, tournoi, ...) sont CONSERVÉES telles
#     quelles et fusionnées, dans l'ordre chronologique, avec les nouvelles.

KEY = "results"
MANAGED_TYPES = {"cup", "championship"}          # types remplacés à chaque exécution
FM_OPEN = re.compile(r"^---[ \t]*$")             # 1re ligne du fichier
FM_CLOSE = re.compile(r"^(---|\.\.\.)[ \t]*$")   # fin de l'en-tête YAML (« --- » ou « ... »)
# Clé de premier niveau (colonne 0), éventuellement entre guillemets : results:  /  "results":
KEY_RE = re.compile(r"^(?P<key>([\"']?)" + KEY + r"\2)[ \t]*:(?P<rest>.*)$")
# Valeur « en ligne » acceptée après les deux-points : rien, [], null ou ~, + commentaire éventuel.
# Toute autre valeur (liste en ligne non vide, ancre, bloc littéral...) est refusée par prudence.
REST_OK = re.compile(r"\s*(?:\[\s*\]|null|~)?\s*(?P<comment>#.*)?")
# Début d'une entrée de liste (« - ») et ligne de départ valide : « - clé: ... » ou « - » seul.
ITEM_START = re.compile(r"^(?P<indent>[ \t]*)-(?:[ \t]+|$)")
ITEM_MAPPING = re.compile(r"^[ \t]*-(?:[ \t]*$|[ \t]+[A-Za-z_][\w-]*[ \t]*:)")
# Les quatre champs lus dans les anciennes entrées (le reste de l'entrée est recopié tel quel).
FIELD_RE = re.compile(r"^[ \t]*(?:-[ \t]+)?(?P<k>date|type|opponent|gameNr)[ \t]*:[ \t]*(?P<v>.*)$")
# Formats de date acceptés dans les anciennes entrées (le script écrit les deux premiers).
DATE_FORMATS = ("%d.%m.%Y %H:%M", "%d.%m.%Y", "%Y-%m-%d %H:%M", "%Y-%m-%d")


def parse_scalar(raw):
    """
    Valeur d'un scalaire YAML simple : entre guillemets doubles ou simples, ou brut (dans ce
    cas un commentaire final « # ... » est retiré). Suffisant pour date / type / opponent.
    """
    raw = raw.strip()
    if raw[:1] == '"':
        m = re.match(r'"((?:[^"\\]|\\.)*)"', raw)
        if m:
            try:
                return json.loads('"' + m.group(1) + '"')   # échappements \" \\ \uXXXX
            except ValueError:
                return m.group(1)
    if raw[:1] == "'":
        m = re.match(r"'((?:[^']|'')*)'", raw)
        if m:
            return m.group(1).replace("''", "'")
    return re.sub(r"\s+#.*$", "", raw).strip()


def parse_date_value(s):
    """Date d'une ancienne entrée -> datetime, ou None si le format n'est pas reconnu."""
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(s.strip(), fmt)
        except ValueError:
            pass
    return None


def parse_items(block_lines, path):
    """
    Découpe les lignes du bloc (après la ligne de clé) en entrées de liste. Chaque entrée est
    un dictionnaire : lines (texte d'origine, commentaires qui la PRÉCÈDENT inclus), fields
    (date / type / opponent lus), indent (colonne du « - »). Sort en erreur si le bloc n'est pas
    une liste d'objets (entrée en ligne « - {..} », valeur simple, indentation incohérente).
    Lignes vides ignorées ; un commentaire est rattaché à l'entrée qui le suit.
    """
    items, pending, cur, item_indent = [], [], None, None
    for raw in block_lines:
        line = raw.rstrip("\r\n")
        s = line.strip()
        if s == "":
            continue
        if s.startswith("#"):
            pending.append(raw)                    # rattaché à l'entrée suivante
            continue
        m = ITEM_START.match(line)
        if m and (item_indent is None or m.group("indent") == item_indent):
            if not ITEM_MAPPING.match(line):
                die(f"{path} : entrée de « {KEY} » non gérée (seules les entrées « - clé: valeur » "
                    f"sont reconnues) : {s!r}. Fichier non modifié.")
            item_indent = m.group("indent")
            cur = {"lines": pending + [raw], "fields": {}, "indent": len(item_indent)}
            items.append(cur)
            pending = []
        elif m and len(m.group("indent")) < len(item_indent or ""):
            die(f"{path} : indentation incohérente dans « {KEY} » : {s!r}. Fichier non modifié.")
        elif cur is None:
            die(f"{path} : le contenu de « {KEY} » n'est pas une liste d'entrées « - clé: valeur » "
                f"({s!r}). Fichier non modifié.")
        else:
            cur["lines"] += pending + [raw]        # suite de l'entrée (commentaires internes inclus)
            pending = []
        fm = FIELD_RE.match(line)
        if fm:
            cur["fields"].setdefault(fm.group("k"), parse_scalar(fm.group("v")))
    return items


def reindent(item_lines, base, eol):
    """
    Ré-indente une ancienne entrée au format de sortie (« - » en colonne 2), car toutes les
    entrées d'une liste YAML doivent avoir la même indentation. L'indentation relative des lignes
    de l'entrée est conservée ; les fins de ligne sont alignées sur celles du fichier.
    """
    out = []
    for raw in item_lines:
        line = raw.rstrip("\r\n")
        body = line[base:] if line[:base].strip() == "" else line.lstrip()
        out.append("  " + body + eol)
    return out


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
    key_idx, key_match, comment, kept, replaced = None, None, None, [], 0
    if hits:
        key_idx, key_match = hits[0]
        rest = REST_OK.fullmatch(key_match.group("rest"))
        if not rest:
            die(f"{path} : la valeur en ligne de « {KEY} » n'est pas gérée "
                f"({key_match.group('rest').strip()!r}) ; supprimez-la ou mettez la liste "
                f"sur les lignes suivantes. Fichier non modifié.")
        comment = rest.group("comment")
 
        # Anciennes entrées : celles dont le type n'est PAS cup/championship sont conservées
        # (une entrée sans type l'est aussi : dans le doute on ne supprime rien).
        end = block_end(lines, key_idx, close)
        items = parse_items(lines[key_idx + 1:end + 1], path)
        kept = [it for it in items if norm(it["fields"].get("type", "")) not in MANAGED_TYPES]
        replaced = len(items) - len(kept)
 
    return {"path": path, "bom": bom, "lines": lines, "close": close, "eol": eol,
            "key_idx": key_idx, "key_match": key_match, "comment": comment,
            "kept": kept, "replaced": replaced, "pure": pure, "created": created}


def block_end(lines, key_idx, close):
    """
    Index de la DERNIÈRE ligne du bloc qui commence à la ligne de clé key_idx. Appartiennent
    au bloc les lignes suivantes indentées, ou commençant par « - » (liste non indentée) ;
    les lignes vides et les commentaires en colonne 0 sont inclus seulement s'ils sont suivis
    d'une autre ligne du bloc (donc un commentaire placé APRÈS le bloc est conservé). Le bloc
    s'arrête à la prochaine clé de premier niveau ou à la fin de l'en-tête (index close).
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


def apply_update(plan, rows):
    """
    Écrit dans la zone YAML du fichier (en-tête Markdown ou YAML pur) l'entrée KEY : nouvelles
    entrées (rows) + anciennes entrées conservées (autres types que cup/championship), triées par
    date (voir newest_first). Une ancienne entrée conservée est écartée si une nouvelle entrée a
    le même numéro de match (gameNr) ou, à défaut, le même JOUR, le même adversaire et le même
    type (doublon, par exemple un « playoff » écrit lors d'une exécution précédente).
    """
    # SENS DU TRI : SEULE ligne qui diffère entre ssh_results.py et ssh_fixtures.py.
    newest_first = True    # ssh_results.py : plus récent d'abord  |  ssh_fixtures.py : mettre False
 
    eol, lines, close = plan["eol"], plan["lines"], plan["close"]
 
    # Entrées à écrire : (clé de tri, lignes). Clé de tri : (0, date, rang) ; groupe 1 = date illisible.
    entries, order = [], 0
    for r in rows:
        entries.append(((0, r["dt"], order), [l + eol for l in row_lines(r)]))
        order += 1
 
    new_keys = {(r["dt"].date(), norm(r["opponent"]), norm(r["type"])) for r in rows}
    new_nrs = {r["gameNr"] for r in rows if r["gameNr"]}   # numéros de match des nouvelles entrées
    kept_n = 0
    for it in plan["kept"]:
        f = it["fields"]
        dt = parse_date_value(f.get("date", ""))
        # Doublon d'une nouvelle entrée : même numéro de match (critère le plus sûr, si l'ancienne
        # entrée en a un), sinon même jour + même adversaire + même type. On garde la nouvelle.
        if (f.get("gameNr") and f["gameNr"] in new_nrs) or \
           (dt is not None and (dt.date(), norm(f.get("opponent", "")), norm(f.get("type", ""))) in new_keys):
            continue
        if dt is None:
            print(f"Entrée conservée à date illisible ({f.get('date', '?')!r}) : placée en fin de "
                  f"liste.", file=sys.stderr)
        key = (0, dt, order) if dt is not None else (1, datetime.min, order)
        entries.append((key, reindent(it["lines"], it["indent"], eol)))
        order += 1
        kept_n += 1
    # Tri stable : à date égale, les nouvelles entrées restent avant les anciennes conservées.
    # Les entrées à date illisible (groupe 1) sont placées en fin de liste, dans leur ordre d'origine.
    dated = sorted((e for e in entries if e[0][0] == 0), key=lambda e: e[0][1], reverse=newest_first)
    undated = [e for e in entries if e[0][0] == 1]
    entries = dated + undated
 
    # Ligne de clé : celle d'origine est conservée (guillemets éventuels, commentaire en fin de
    # ligne) ; seule la valeur change. « [] » seulement si la liste est entièrement vide.
    key_text = plan["key_match"].group("key") if plan["key_match"] else KEY
    head = f"{key_text}:" + (" []" if not entries else "")
    if plan["comment"]:
        head += "  " + plan["comment"]
    block = [head + eol] + [l for _, ls in entries for l in ls]
 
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
        action = "mise à jour"
 
    out = ("\ufeff" if plan["bom"] else "") + "".join(lines)
    try:
        with open(plan["path"], "w", encoding="utf-8", newline="") as f:   # newline="" : fins de ligne intactes
            f.write(out)
    except OSError as e:
        die(f"{plan['path']} : écriture impossible ({e.strerror or e}).")
    ok(f"{KEY} {action} dans {plan['path']} : {len(rows)} nouvelles entrées, "
       f"{kept_n} conservées (autres types), {plan['replaced']} anciennes cup/championship remplacées")
    

# =============================================================================
# Orchestration
# =============================================================================

def build_rows(leagues, team, partial, max_pages, delay, fetch=None):
    """
    Pour chaque ligue : télécharge tous les matchs, puis fusionne le tout, ne garde
    que ceux de l'équipe demandée, et les trie du plus récent au plus ancien.
    """
    if fetch is None:
        session = requests.Session()   # réutilise la connexion HTTP entre les requêtes
        session.headers["User-Agent"] = "Mozilla/5.0 (compatible; results-script/1.0)"
        def fetch(url):
            r = session.get(url, timeout=30)
            r.encoding = "utf-8"   # la page est en UTF-8 (cf. <meta charset>) ; évite un mauvais décodage des accents
            return r

    # Dédoublonnage : clé (ligue, n° de match). Une même page peut être lue deux fois
    # (page par défaut + lien start=N), et le même match ne doit sortir qu'une fois.
    unique = {}
    for league in leagues:
        for g in crawl_league(league, max_pages, delay, fetch):
            unique[(league, g["id"])] = g

    target = norm(team)
    warned = set()   # annotations inconnues déjà signalées
    rows = []

    for g in unique.values():
        h, a = norm(g["home"]), norm(g["away"])
        # Égalité exacte par défaut (« Oberwil Rebells 1 » != « Oberwil Rebells 2 ») ;
        # sous-chaîne avec --partial.
        is_home = (target in h) if partial else (h == target)
        is_away = (target in a) if partial else (a == target)
        if not (is_home or is_away):
            continue   # match d'une autre équipe

        # Résultat du point de vue de NOTRE équipe (us = nous, them = adversaire).
        us, them = (g["gh"], g["ga"]) if is_home else (g["ga"], g["gh"])

        rows.append({
            "dt": g["dt"],                                    # clé de tri (non écrite)
            # « 31.01.2027 14:00 » si le site donne l'heure, sinon « 31.01.2027 » seul.
            "date": g["dt"].strftime("%d.%m.%Y %H:%M" if g["has_time"] else "%d.%m.%Y"),
            "opponent": g["away"] if is_home else g["home"],
            "venueType": "domicile" if is_home else "extérieur",
            "type": match_type(g["league"]),
            # Le score reste dans l'ordre du site (domicile — visiteur), pas celui de l'équipe.
            "score": format_score(g["gh"], g["ga"], g["extra"], warned),
            "result": "Victoire" if us > them else "Défaite" if us < them else "Nul",
            "gameNr": g["gameNr"],                            # numéro de match du site
        })

    # Plus récent d'abord (date + heure). Le tri de Python est stable : à date/heure
    # égales, l'ordre d'arrivée est conservé.
    rows.sort(key=lambda r: r["dt"], reverse=True)
    return rows


def parse_leagues(values):
    """
    Aplatit la valeur de --league : accepte « 292 300 », « 292,300 » ou plusieurs --league.
    Retire les doublons en conservant l'ordre, et refuse tout ce qui n'est pas un entier.
    """
    leagues = []
    for v in values:
        for part in v.split(","):
            part = part.strip()
            if not part:
                continue
            if not part.isdigit():
                die(f"Numéro de ligue invalide : {part!r}")
            if part not in leagues:
                leagues.append(part)
    return leagues


def main():
    ap = argparse.ArgumentParser(
        description="Résultats passés d'une équipe Swiss Streethockey -> YAML")
    # nargs="+" : une ou plusieurs valeurs après --league ; action="extend" : permet aussi
    # de répéter l'option (--league 292 --league 300) en cumulant les valeurs.
    ap.add_argument("--league", required=True, nargs="+", action="extend",
                    help="numéro(s) de ligue (?league=), ex. 292 300 (championnat + coupe)")
    ap.add_argument("--team", required=True, help='nom exact de l\'équipe, ex. "Oberwil Rebells 1"')
    ap.add_argument("--partial", action="store_true",
                    help="correspondance par sous-chaîne au lieu de l'égalité exacte")
    ap.add_argument("--max-pages", type=int, default=60,
                    help="garde-fou : nombre max de pages téléchargées PAR ligue")
    ap.add_argument("--delay", type=float, default=1.0, help="pause entre deux pages (secondes)")
    ap.add_argument("-o", "--output",
                    help="fichier Markdown à en-tête YAML dont l'entrée « results » est mise à jour "
                         "(erreur si pas d'en-tête YAML) ; sans -o : sortie standard")
    args = ap.parse_args()

    leagues = parse_leagues(args.league)
    # Avec -o : on valide le fichier cible AVANT tout téléchargement (échec rapide, rien n'est écrit).
    plan = plan_update(args.output) if args.output else None
    try:
        rows = build_rows(leagues, args.team, args.partial, args.max_pages, args.delay)
    except requests.RequestException as e:
        die(f"échec du téléchargement : {e}")

    if not rows:
        print("Aucun résultat pour cette équipe (vérifier le nom exact et les ligues).",
              file=sys.stderr)

    if plan:
        apply_update(plan, rows)              # met à jour l'entrée dans le fichier .md
    else:
        sys.stdout.write(to_yaml(rows))       # sans -o : comportement inchangé


if __name__ == "__main__":
    main()