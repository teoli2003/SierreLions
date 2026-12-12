## Gérer les équipes (`data/teams.yaml`)

Cette section explique comment ajouter, modifier ou supprimer une équipe dans le site **Sierre Lions** à partir de `data/teams.yaml` et des fichiers associés dans `/content/equipes/` et `/static/images/`.

### Ajouter ou modifier une équipe

#### 1. Récupérer les identifiants sur le site de Swiss Street Hockey

Avant de modifier la configuration, rendez-vous sur le site de **Swiss Street Hockey** afin de relever les identifiants numériques correspondant à l'équipe :

* **`league`** : identifiant de la ligue / du championnat dans lequel évolue l'équipe (ex. `292`, `2105`).
* **`cup`** : identifiant de la coupe si l'équipe participe à une compétition de coupe (ex. `300` ; optionnel si l'équipe n'a pas de coupe associée, comme les catégories jeunes ou vétérans).

Pour trouver ces valeurs, exécutez les opérations suivantes:

1. Allez sur la page: `https:www.swiss-streethockey.ch/fr/game-center`.
![Menu de sélection de la league sur le site de Swiss Street Hockey](SSH_game_center.png){width=100%}
2. Sélectionnez la ligue qui vous intéresse en cliquant sur le lien.
![La ligue _Swiss Cup_ en cours de sélection](Swiss_Cup_selection.png){width=100%}
3. Attendez qu'elle se soit chargée et le numéro de la ligue, ou de la coupe, s'affichera dans son URL.
![Le numéro de la ligue dans l'URL](League_number_in_URL.png){width=100%}
4. Utilisez ensuite ce numéro, ici `300`, dans les points suivants.

#### 2. Ajouter ou mettre à jour l'entrée dans `data/teams.yaml`

Ajoutez un nouvel élément à la liste dans `data/teams.yaml` (ou modifiez un bloc existant) en respectant l'indentation en espaces :

```yaml
- title: "Nom affiché de l'équipe"
  description: "Courte présentation de l'équipe."
  page: "identifiant-page"
  teamName: "Nom officiel de l'équipe chez Street Swiss Hockey"
  league: 292
  cup: 300
  clubs: [ "Sierre Lions" ]
  newsId: "identifiant-actualites"
  championship: "Nom du championnat"
  heroImage: "/images/nom-image.png"
```

##### Description des champs YAML

| Champ | Obligatoire | Explication |
| :--- | :--- | :--- |
| `title` | Oui | Titre affiché pour l'équipe. |
| `description` | Oui | Courte description éditoriale. |
| `page` | Oui | Nom de la page/fichier Markdown associé (utilisé pour `/content/equipes/$page.md` ou `/content/equipes/$page/`). |
| `teamName` | Oui | Nom exact de l'équipe tel qu'il apparaît dans les compétitions de Swiss Street Hockey. |
| `league` | Oui | Identifiant numérique de la ligue récupéré sur le site de Swiss Street Hockey. |
| `cup` | Non | Identifiant numérique de coupe récupéré sur le site de Swiss Street Hockey. |
| `clubs` | Oui | Liste des clubs concernés (ex. `[ "Sierre Lions" ]` ou `[ "Sierre Lions", "SHC Diabla" ]`). |
| `newsId` | Oui | Identifiant utilisé pour rattacher les actualités de l'équipe (`visibility` dans `data/news.yaml`). |
| `championship` | Non | Libellé lisible du championnat. |
| `heroImage` | Non | Chemin vers l'image d'illustration dans `/images/` (ex. `"/images/nom-image.png"`). |

#### 3. Créer ou modifier le fichier de contenu dans `/content/equipes/`

Pour chaque équipe, créez (ou mettez à jour) le fichier correspondant à la valeur de `page` définie dans `data/teams.yaml` (par exemple `/content/equipes/mon-equipe.md`).

Ce fichier doit contenir uniquement l'en-tête de base et la présentation de l'équipe, **sans** les sections `fixtures`, `results`, `topScorers`, ni `standings`, qui sont gérées automatiquement :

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

---

### Supprimer une équipe

Pour retirer définitivement une équipe du site, supprimez son entrée de configuration ainsi que les fichiers qui lui sont rattachés :

1. **Supprimer le bloc dans `data/teams.yaml`** : retirez l'entrée complète correspondant à l'équipe (de la ligne commençant par `- title:` jusqu'à la fin de ses propriétés). Notez au préalable les valeurs des champs `page`, `heroImage` et `newsId`.
2. **Supprimer la page de contenu dans `/content/equipes/`** : supprimez le fichier Markdown associé correspondant au champ `page` (ex. `/content/equipes/nom_d_equipe.md`).
3. *(Optionnel)* **Supprimer l'image associée** : si l'équipe utilisait une image dédiée renseignée dans `heroImage` (ex. `/static/images/nom-image.png``) et qu'elle n'est plus utilisée ailleurs, supprimez ce fichier image.
4. *(Optionnel)* **Nettoyer `data/news.yaml` et `schemas/news.schema.json`** : retirez l'identifiant `newsId` de l'équipe dans le champ `visibility` des actualités existantes dans `data/news.yaml` (et, le cas échéant, de l'énumération autorisée dans le schéma des actualités) afin d'éviter toute erreur de validation.

---

### Méthode 1 : Mise à jour en local (Git)

1. Récupérez la dernière version du dépôt :

   ```bash
   git checkout main
   git pull
   ```

2. *(Optionnel mais recommandé)* Créez une branche dédiée :

   ```bash
   git checkout -b teams/gestion-equipe
   ```

3. Effectuez vos ajouts, modifications ou suppressions dans `data/teams.yaml`, `/content/equipes/` et `/images/`.
4. Validez vos modifications (vérification YAML / validation contre les schémas et aperçu local avec Hugo).
5. Committez et poussez :

   ```bash
   git add data/teams.yaml content/equipes/ images/
   git commit -m "feat(teams): mise à jour des équipes"
   git push -u origin teams/gestion-equipe
   ```

6. Ouvrez une **Pull Request (PR)** sur GitHub si vous travaillez sur une branche, ou fusionnez directement si vous avez les droits et que le workflow le permet.

### Méthode 2 : Mise à jour via l'interface GitHub

#### Sans Pull Request (commit direct)

1. Rendez-vous sur `https://github.com/teoli2003/SierreLions`.
2. Gérez les fichiers annexes :

   * **Ajout/Modification** : téléversez l'image éventuelle dans `images/` via **Add file > Upload files**, puis créez ou modifiez le fichier dans `content/equipes/`.
   * **Suppression** : ouvrez le fichier dans `content/equipes/` (et l'image éventuelle dans `images/`), puis cliquez sur **... > Delete file**.

3. Ouvrez `data/teams.yaml` et cliquez sur l'icône **crayon (Edit this file)** en haut à droite pour ajouter, modifier ou retirer le bloc de l'équipe.
4. En bas de page, saisissez un message de commit, sélectionnez **Commit directly to the `main` branch** (ou la branche cible), puis cliquez sur **Commit changes**.

#### Avec Pull Request (PR)

1. Créez ou sélectionnez votre branche sur GitHub (ou travaillez depuis un *fork*).
2. Effectuez vos ajouts, modifications ou suppressions dans `images/`, `content/equipes/` et `data/teams.yaml` sur cette branche.
3. Lors de l'enregistrement de vos modifications, choisissez **Create a new branch for this commit and start a pull request** (ou **Propose changes** sur un *fork*).
4. Nommez la branche, renseignez le titre et la description de la PR, puis cliquez sur **Create pull request** pour relecture et fusion.
