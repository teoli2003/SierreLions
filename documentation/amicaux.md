## Gestion des matchs amicaux

Cette section explique comment **ajouter**, **retirer** ou **transformer en résultat** les matchs amicaux d'une équipe dans le site **Sierre Lions**.

Contrairement aux rencontres officielles de championnat (`championship`) ou de coupe (`cup`) importées automatiquement depuis le site de Swiss Street Hockey, les matchs amicaux (`type: "friendly"`) sont gérés manuellement dans le fichier Markdown de l'équipe concernée.

### Identifier le fichier de l'équipe

Ouvrez le fichier correspondant à l'équipe dans le répertoire `content/equipes/<nom_equipe>.md` (où `<nom_equipe>` correspond au slug `page` défini dans `data/teams.yaml`, par exemple `content/equipes/premiere.md`, `content/equipes/equipe2.md`, `content/equipes/u18.md`, etc.).

### Règle de nommage pour l'identifiant unique (`gameNr`)

Chaque match amical doit posséder un identifiant unique dans le champ `gameNr`, construit sur le modèle suivant :

```
Friendly-<nom_equipe>-<YYYY>-<N>
```

* **`<nom_equipe>`** : identifiant de l'équipe (par exemple `U18`, `premiere`, `equipe2`).
* **`<YYYY>`** : année civile du match (par exemple `2027`).
* **`<N>`** : numéro séquentiel commençant à `1` pour l'année concernée, puis `2`, `3`, `4`, etc. (ex. `Friendly-U18-2027-1`, `Friendly-U18-2027-2`).

::: note
**Note :** Cet identifiant `gameNr` est utilisé pour générer l'identifiant unique (`UID`) de l'événement dans le calendrier `.ics` de l'équipe. Conserver un `gameNr` unique — et ne jamais réutiliser un numéro déjà attribué — permet aux abonnés au calendrier de recevoir automatiquement les mises à jour (changement d'horaire, de lieu ou annulation) sans créer de doublons.
:::

### Ajouter un match amical à venir (`fixtures`)

Les matchs à venir sont listés sous la clé `fixtures` dans l'en-tête YAML (frontmatter) du fichier `content/equipes/<nom_equipe>.md`.

#### Cas A : La section `fixtures` existe déjà

Ajoutez une nouvelle entrée dans la liste `fixtures` :

```yaml
fixtures:
  - date: "06.01.2027 14:00"
    opponent: "SHC Belpa 1107 1"
    venue: "Sierre"
    type: "friendly"
    gameNr: "Friendly-U18-2027-1"
```

#### Cas B : La section `fixtures` n'existe pas encore dans le fichier

Si le fichier de l'équipe ne comporte pas encore de matchs à venir, créez la clé `fixtures:` dans l'en-tête YAML (avant `results:` ou avant le `---` de fermeture) :

```yaml
---
title: "Sierre Lions U18"
description: "Notre catégorie U18."
layout: "team"
outputs:
  - HTML
  - ICS
fixtures:
  - date: "06.01.2027 14:00"
    opponent: "SHC Belpa 1107 1"
    venue: "Sierre"
    type: "friendly"
    gameNr: "Friendly-U18-2027-1"
---
```

#### Détail des champs d'un match à venir

* **`date`** : date et heure au format `"JJ.MM.AAAA HH:MM"`.
* **`opponent`** : nom de l'équipe adverse.
* **`venue`** : lieu ou localité de la rencontre (ex. `"Sierre"`).
* **`type`** : doit obligatoirement valoir `"friendly"`.
* **`gameNr`** : identifiant unique au format `"Friendly-<nom_equipe>-<YYYY>-<N>"`.

### Transformer un match amical joué en résultat (`results`)

Une fois le match amical disputé, il faut le retirer de `fixtures` et l'ajouter dans `results` :

1. **Supprimez** l'entrée correspondante dans la section `fixtures`. *(Si c'était le dernier match à venir, vous pouvez supprimer la clé `fixtures:` devenue vide.)*
2. **Ajoutez** l'entrée dans la section `results` (en haut de la liste pour conserver l'ordre chronologique inverse), en conservant le **même `gameNr`**.

#### Cas A : La section `results` existe déjà

```yaml
results:
  - date: "06.01.2027"
    opponent: "SHC Belpa 1107 1"
    venueType: "domicile"
    type: "friendly"
    score: "6 — 4"
    result: "Victoire"
    gameNr: "Friendly-U18-2027-1"
```

#### Cas B : La section `results` n'existe pas encore dans le fichier

Si l'équipe n'a encore aucun résultat enregistré, créez la clé `results:` dans l'en-tête YAML avant le `---` de fermeture :

```yaml
---
title: "Sierre Lions U18"
description: "Notre catégorie U18."
layout: "team"
outputs:
  - HTML
  - ICS
results:
  - date: "06.01.2027"
    opponent: "SHC Belpa 1107 1"
    venueType: "domicile"
    type: "friendly"
    score: "6 — 4"
    result: "Victoire"
    gameNr: "Friendly-U18-2027-1"
---
```

#### Détail des champs d'un résultat

* **`date`** : date du match au format `"JJ.MM.AAAA"` (sans l'heure).
* **`opponent`** : nom de l'équipe adverse.
* **`venueType`** : `"domicile"` ou `"extérieur"`.
* **`type`** : doit obligatoirement valoir `"friendly"`.
* **`score`** : score final (ex. `"6 — 4"` ou `"0 — 8"`).
* **`result`** : issue de la rencontre (`"Victoire"`, `"Défaite"` ou `"Match nul"`).
* **`gameNr`** : identifiant unique repris de `fixtures` (ex. `"Friendly-U18-2027-1"`).

### Retirer ou annuler un match amical

Pour supprimer un match amical (par exemple en cas d'annulation) :

1. Ouvrez `content/equipes/<nom_equipe>.md`.
2. Supprimez le bloc complet du match concerné sous `fixtures` (ou sous `results`).
3. Si la liste `fixtures` ou `results` ne contient plus aucun élément après suppression, supprimez également la ligne `fixtures:` ou `results:` correspondante afin de ne pas laisser de clé YAML vide.

> **Attention :** Si vous ajoutez un autre match amical plus tard dans la même année, continuez d'incrémenter le compteur `gameNr` (par exemple `-2`, `-3`) sans réutiliser l'identifiant du match annulé, afin d'éviter tout conflit dans les calendriers `.ics` déjà synchronisés.

### Méthode 1 : Mise à jour en local (Git)

1. Récupérez la dernière version du dépôt :

```bash
git switch main
git pull
```

2. _(Optionnel mais recommandé)_ Créez une branche dédiée :

```bash
git checkout -b teams/amicaux-u18
```

3. Modifiez le fichier `content/equipes/<nom_equipe>.md` pour ajouter, convertir ou retirer le match amical.
4. Vérifiez la syntaxe YAML et l'aperçu local si disponible, puis validez et poussez vos modifications :

```bash
git add content/equipes/
git commit -m "Mise à jour des matchs amicaux"
git push
```

### Méthode 2 : Mise à jour via l'interface GitHub

1. Ouvrez le dépôt sur **GitHub** et naviguez jusqu'au fichier `content/equipes/<nom_equipe>.md`.
2. Cliquez sur l'icône d'édition (**Edit this file**).
3. Ajoutez, modifiez ou supprimez les entrées YAML sous `fixtures` et/ou `results` en veillant à respecter l'indentation (2 espaces par niveau) et l'unicité de `gameNr`.
4. Renseignez un message de commit clair et enregistrez vos modifications (ou ouvrez une pull request).
