## Gérer les équipes(`data/teams.yaml`)

Ce guide explique comment ajouter une nouvelle équipe dans le site **Sierre Lions** à partir de `data/teams.yaml` et des pages associées dans `/content/equipes/`.

### Récupérer les identifiants sur le site de SSH

Avant de modifier la configuration, rendez-vous sur le site de **SSH (Swiss Street Hockey)** afin de relever les identifiants numériques correspondant à l'équipe :

* **`league`** : identifiant de la ligue / du championnat dans lequel évolue l'équipe (ex. `292`, `2105`).

* **`cup`** : identifiant de la coupe si l'équipe participe à une compétition de coupe (ex. `300` ; optionnel si l'équipe n'a pas de coupe associée, comme les catégories jeunes ou vétérans).

### Ajouter l'entrée dans `data/teams.yaml`

Ajoutez un nouvel élément à la liste dans `data/teams.yaml` en respectant la structure des équipes existantes :

```yaml
- title: "Nom affiché de l'équipe"
  description: "Courte présentation de l'équipe."
  page: "identifiant-page"
  teamName: "Nom officiel de l'équipe chez SSH"
  league: 292
  cup: 300
  clubs: [ "Sierre Lions" ]
  newsId: "identifiant-actualites"
  championship: "Nom du championnat"
  heroImage: "/images/nom-image.png"

```

#### Champs principaux

* **`title`** : titre affiché pour l'équipe.

* **`description`** : courte description éditoriale.

* **`page`** : nom de la page/fichier Markdown associé (utilisé pour `/content/equipes/$page.md` ou `/content/equipes/$page/` selon la convention de votre contenu).

* **`teamName`** : nom exact de l'équipe tel qu'il apparaît dans les compétitions SSH.

* **`league`** : identifiant numérique récupéré sur le site de SSH.

* **`cup`** : identifiant numérique de coupe récupéré sur le site de SSH (optionnel).

* **`clubs`** : liste des clubs concernés (ex. `[ "Sierre Lions" ]` ou `[ "Sierre Lions", "SHC Diabla" ]`).

* **`newsId`** : identifiant utilisé pour rattacher les actualités de l'équipe.

* **`championship`** : libellé lisible du championnat (optionnel).

* **`heroImage`** : chemin vers l'image d'illustration dans `/images/` (optionnel).

### Créer le fichier de contenu dans `/content/equipes/mon_équipe.md`

Pour chaque nouvelle équipe, créez le fichier correspondant à la valeur de `page` définie dans `data/teams.yaml` (dans `/content/equipes/mon_équipe.md`, où `mon_équipe.md` correspond à la valeur de `page`.

Ce fichier doit contenir uniquement l'en-tête de base et la présentation de l'équipe, **sans** les sections `fixtures`, `results`, `topdcorers`, ni `standings`, qui sont gérées automatiquement ou non incluses manuellement :

```md
---
title: "Nom officiel de l'équipe"
description: "Description de l'équipe."
layout: "team"
outputs:
  - HTML
  - ICS
---
## Présentation

Texte de présentation de l'équipe.

```

### Méthode 1 : Mise à jour en local

1. Récupérez la dernière version du dépôt :

```bash
git switch main
git pull


```

2. *(Optionnel mais recommandé)* Créez une branche dédiée :

```bash
git checkout -b teams/nouvelle-equipe


```

3. Ajoutez l'image éventuelle dans `images/`, mettez à jour `data/teams.yaml` avec les valeurs `league` et `cup` récupérées sur SSH, puis créez le fichier dans `/content/equipes/$page` (sans `fixtures`, `results`, `topScorers` et `standings`).

4. Validez vos modifications (vérification YAML / validation et aperçu local si disponible), puis validez et poussez vos changements :

```bash
git add data/teams.yaml content/equipes/ images/
git commit -m "Ajout d'une nouvelle équipe"
git push


```

### Méthode 2 : Mise à jour via l'interface GitHub

1. Ouvrez le dépôt sur **GitHub** et placez-vous sur la branche cible (ou créez une nouvelle branche / pull request).

2. Modifiez directement `data/teams.yaml` pour ajouter la nouvelle équipe avec ses identifiants `league` et `cup` trouvés sur le site de SSH.

3. Créez le fichier correspondant dans `/content/equipes/$page` (où `$page` correspond à la valeur de `page` dans `data/teams.yaml`), en ne conservant que l'en-tête et la présentation (sans `fixtures`, `results`, `topScorers` ni `standings`).

4. Ajoutez un message de commit clair et enregistrez vos modifications (ou ouvrez une pull request) afin de déclencher la validation et le déploiement.
