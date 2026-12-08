## Ajouter une nouvelle actualité (`data/news.yaml`)

Dans cette section nous allons voir comment publier une nouvelle actualité dans le dépôt `teoli2003/SierreLions` en modifiant le fichier `news.yaml` conformément au schéma `news.schema.json`.

### Structure d'une entrée dans `data/news.yaml`

Le fichier `news.yaml` contient une liste d'actualités. Chaque élément doit respecter les règles du schéma (aucune propriété supplémentaire non prévue n'est autorisée).

Champs obligatoires :

- `startdate` : date et heure de début de publication.
- `enddate` : date et heure de fin de publication.
- `content` : texte de l'actualité (le Markdown est autorisé).
- `visibility` : liste des sections ou équipes où l'actualité s'affiche.

Champ facultatif :

- `image` : chemin relatif commençant par `images/news/` (avec ou sans `/` initial) ou URL `http://` / `https://` se terminant par `.svg`, `.png`, `.jpg`, `.jpeg`, `.webp` ou `.avif`.

#### Exemple d'entrée (`news.yaml`)

Ajoutez la nouvelle entrée dans `news.yaml` en respectant l'indentation en espaces (pas de tabulations) :

```yaml
- startdate: "2026-12-10T08:00:00+01:00"
  enddate: "2026-12-31T23:59:59+01:00"
  image: "images/news/tournoi-noel.jpg"
  content: |
    ### Tournoi de Noël

    Le club organise son traditionnel **tournoi de Noël** !

    Venez nombreux soutenir nos équipes.

    - Début : 14h00
    - Entrée libre
  visibility:
    - main
    - U12
```

### Comprendre les dates, les heures, `startdate` et `enddate`

Les champs `startdate` et `enddate` définissent la **fenêtre de publication** (quand l'actualité commence à être visible et quand elle cesse de l'être) au format **ISO 8601** avec date, heure et fuseau horaire :

`AAAA-MM-JJTHH:MM:SS+HH:MM`

- **Date (`AAAA-MM-JJ`)** : année, mois sur 2 chiffres, jour sur 2 chiffres (ex. `2026-12-10`).
- **Séparateur `T`** : sépare la date de l'heure.
- **Heure (`HH:MM:SS`)** : heure sur 24 heures, minutes et secondes (ex. `00:00:00` pour le début de journée, `23:59:59` pour la fin de journée).
- **Fuseau horaire (`+01:00` / `+02:00`)** : indique le décalage par rapport à UTC. En Suisse (`Europe/Zurich`), utilisez `+01:00` en heure d'hiver (CET) et `+02:00` en heure d'été (CEST).
- **`startdate`** : moment à partir duquel l'actualité est active/affichée.
- **`enddate`** : moment à partir duquel l'actualité expire et n'est plus affichée. Vérifiez que `enddate` est bien postérieure à `startdate` et couvre toute la durée souhaitée.

### Le champ `visibility`

`visibility` est une **liste (tableau YAML)** qui détermine où l'actualité apparaît :

- **Une seule valeur** : liste d'un élément.

  ```yaml
  visibility:
    - main
  ```

- **Plusieurs valeurs** : plusieurs éléments sous `visibility:` (sans doublons).

  ```yaml
  visibility:
    - main
    - premier
    - U18
  ```

- **Zéro valeur (`[]`)** : en syntaxe YAML pure, une liste vide s'écrit `visibility: []` (aucune section sélectionnée). **Attention :** le champ `visibility` est obligatoire ; pour qu'une news ne s'affiche nulle part, vous ne pouvez pas simplement supprimer le champ, vous devez utiliser cette méthode.

#### Valeurs possibles (`enum`)

| Valeur | Explication |
| :--- | :--- |
| `all` | S'affiche sur la page d'accueil et sur chaque page d'équipe |
| `main` | S'affiche sur la page d'accueil |
| `premier` | S'affiche sur la page de la première équipe |
| `equipe2` | S'affiche sur la page de l'équipe réserve (la 2e équipe) |
| `U18` | S'affiche sur la page des U18 |
| `U12` | S'affiche sur la page des U12 |
| `U9` | S'affiche sur la page des U9 |
| `veterans` | S'affiche sur la page des vétérans |
| `feminines` | S'affiche sur la page de l'équipe féminine |

### Retirer entièrement une actualité

Pour retirer définitivement une actualité de la publication, vous avez deux options selon votre besoin :

1. **Supprimer l'entrée complète dans `news.yaml`** : retirez tout le bloc correspondant à la *news* (de la ligne commençant par `- startdate:` jusqu'à la fin de son champ `visibility`), puis committez la modification.
2. **Masquer temporairement sans supprimer l'historique** :
   - passez `visibility: []` (aucune section ciblée), **ou**
   - avancez `enddate` à une date/heure déjà passée.

*(Optionnel)* Si l'actualité utilisait une image locale dédiée dans `images/news/` qui n'est plus utilisée ailleurs, vous pouvez également supprimer ce fichier image dans le même commit ou la même PR.

### Méthode 1 : Mise à jour en local (Git)

1. Récupérez la dernière version du dépôt :

   ```bash
   git checkout main
   git pull
   ```

2. *(Optionnel mais recommandé)* Créez une branche dédiée :

   ```bash
   git checkout -b news/mon-actualite
   ```

3. Ajoutez l'image éventuelle dans `images/news/` et modifiez `news.yaml`.
4. Validez vos modifications (vérification YAML / validation contre `news.schema.json` et aperçu local si disponible).
5. Committez et poussez :

   ```bash
   git add news.yaml images/news/
   git commit -m "feat(news): ajout d'une nouvelle actualité"
   git push -u origin news/mon-actualite
   ```

6. Ouvrez une **Pull Request (PR)** sur GitHub si vous travaillez sur une branche, ou fusionnez directement si vous avez les droits et que le workflow le permet.

### Méthode 2 : Mise à jour via l'interface GitHub

#### Sans Pull Request (commit direct)

1. Rendez-vous sur `https://github.com/teoli2003/SierreLions` et ouvrez `news.yaml` (si vous ajoutez une image, téléversez-la d'abord dans `images/news/` via **Add file > Upload files**).
2. Cliquez sur l'icône **crayon (Edit this file)** en haut à droite du fichier.
3. Ajoutez votre bloc d'actualité en respectant l'indentation et le format ISO 8601.
4. Utilisez l'onglet **Preview** pour relire votre texte et votre Markdown.
5. En bas de page, saisissez un message de commit, sélectionnez **Commit directly to the `main` branch** (ou la branche cible), puis cliquez sur **Commit changes**.

#### Avec Pull Request (PR)

1. Ouvrez `news.yaml` sur GitHub et cliquez sur l'icône **crayon (Edit this file)** (si vous avez déjà une branche ou un fork, sélectionnez-le d'abord).
2. Effectuez vos modifications dans `news.yaml` et passez par **Preview** pour vérifier le rendu.
3. Cliquez sur **Commit changes...** en haut à droite.
4. Choisissez **Create a new branch for this commit and start a pull request** (ou **Propose changes** sur un *fork*).
5. Nommez la branche, renseignez le titre et la description de la PR, puis cliquez sur **Create pull request** pour relecture et fusion.
