## Gérer les sponsors et partenaires (`data/sponsors.yaml`)

Dans cette section, nous allons voir comment ajouter, retirer ou classer les partenaires et sponsors dans le dépôt `teoli2003/SierreLions` en modifiant le fichier `data/sponsors.yaml` conformément au schéma `schemas/sponsors.schema.json`.

### Structure d'une entrée dans `data/sponsors.yaml`

Le fichier `data/sponsors.yaml` contient une liste de sponsors. Chaque élément doit respecter les règles définies dans `schemas/sponsors.schema.json` (aucune propriété supplémentaire non prévue n'est autorisée, et la liste doit contenir au moins un sponsor).

Champs obligatoires (tous les champs sont obligatoires) :

* `name` : nom officiel du partenaire ou du sponsor tel qu'il doit apparaître (ex. `"Ville de Sierre"`).
* `type` : catégorie (groupe) de partenariat. Les valeurs autorisées par défaut sont `"or"` ou `"rouge"`.
* `logo` : chemin relatif vers le logo (sans le préfixe `/static`, ex. `"images/sponsors/enseignex.svg"`) ou URL complète `http://` / `https://` se terminant par `.svg`, `.png`, `.jpg`, `.jpeg`, `.webp` ou `.avif`.

#### Bonnes pratiques pour les logos (`static/images/sponsors/`)

* Placez les fichiers images dans le dossier `/static/images/sponsors/` du dépôt.
* **Privilégiez le format `.svg`** (vectoriel) : il garantit un affichage net sur tous les écrans et reste très léger. À défaut, utilisez `.webp`, `.png` ou `.jpg`.
* Utilisez des noms de fichiers simples en minuscules, sans espaces ni accents (ex. `mon-sponsor.svg`).
* Dans `data/sponsors.yaml`, renseignez le chemin relatif tel qu'il est servi par le site : `"images/sponsors/mon-sponsor.svg"` (sans `/static/`).

#### Exemple d'entrée (`data/sponsors.yaml`)

Ajoutez la nouvelle entrée dans `data/sponsors.yaml` en respectant l'indentation en espaces (pas de tabulations) :

```yaml
- name: "Nouveau Partenaire Sàrl"
  type: "or"
  logo: "images/sponsors/nouveau-partenaire.svg"
```

### Le champ `type` (catégories de sponsors)

Le champ `type` permet de regrouper les sponsors par niveau de partenariat sur le site.

| Valeur | Explication |
| :--- | :--- |
| `or` | Partenaires principaux (catégorie Or) |
| `rouge` | Partenaires secondaires / soutiens (catégorie Rouge) |

### Retirer entièrement un sponsor

Pour retirer définitivement un sponsor :

1. **Supprimez le bloc complet dans `data/sponsors.yaml`** : retirez les 3 lignes correspondant au sponsor (de `- name:` jusqu'à `logo:`).
2. *(Optionnel)* **Supprimez le logo associé** dans `/static/images/sponsors/` s'il n'est plus utilisé ailleurs, dans le même commit ou la même Pull Request.

> **Attention :** conformément au schéma (`minItems: 1`), le fichier `data/sponsors.yaml` ne peut pas être entièrement vide ; il doit toujours conserver au moins une entrée valide.

### Créer un nouveau groupe de sponsors

Si le club crée une nouvelle catégorie de partenariat (par exemple `"bronze"` ou `"equipementier"`), il faut procéder en deux étapes : autoriser la catégorie dans le schéma JSON, puis l'afficher dans le gabarit HTML de la page des sponsors.

#### 1. Modifier le schéma (`schemas/sponsors.schema.json`)

1. Ouvrez le fichier `/schemas/sponsors.schema.json`.
2. Repérez la propriété `type` dans `$defs.Sponsor.properties.type` :

   ```json
   "type": {
     "type": "string",
     "enum": ["or", "rouge"],
     "description": "Catégorie de partenariat ('or' ou 'rouge')."
   }
   ```

3. Ajoutez la nouvelle valeur dans le tableau `"enum"` (et mettez à jour la description si nécessaire) :

   ```json
   "type": {
     "type": "string",
     "enum": ["or", "rouge", "bronze"],
     "description": "Catégorie de partenariat ('or', 'rouge' ou 'bronze')."
   }
   ```

#### 2. Afficher le groupe dans la page (`layouts/sponsors/single.html`)

Pour que les sponsors de cette nouvelle catégorie apparaissent sur le site, ajoutez une section dédiée dans le gabarit Hugo `/layouts/sponsors/single.html` en appelant le *partial* `sponsors.html` avec le paramètre `"type"` correspondant :

```html
<section class="section container" aria-labelledby="partners-bronze-title">
    <div class="section-heading"><h2 id="partners-bronze-title">Nos <span>partenaires "BRONZE"</span></h2></div>
    {{ partial "sponsors.html" (dict "type" "bronze") }}
</section>
```

::: note
**Note :** veillez à donner un `id` unique à chaque balise `<h2>` — par exemple `partners-bronze-title` — et à le reporter dans l'attribut `aria-labelledby` de la `<section>` correspondante.
:::

Vous pouvez ensuite utiliser `type: "bronze"` dans `data/sponsors.yaml`.

### Méthode 1 : Mise à jour en local (Git)

1. Récupérez la dernière version du dépôt :

   ```bash
   git checkout main
   git pull
   ```

2. *(Optionnel mais recommandé)* Créez une branche dédiée :

   ```bash
   git checkout -b sponsors/ajout-partenaire
   ```

3. Ajoutez le logo dans `static/images/sponsors/` (de préférence en `.svg`) et modifiez `data/sponsors.yaml` (ainsi que `schemas/sponsors.schema.json` et `layouts/sponsors/single.html` si vous ajoutez un groupe).
4. Validez vos modifications (vérification YAML / validation contre `schemas/sponsors.schema.json` et aperçu local avec Hugo).
5. Committez et poussez :

   ```bash
   git add data/sponsors.yaml static/images/sponsors/ schemas/sponsors.schema.json layouts/sponsors/single.html
   git commit -m "feat(sponsors): ajout d'un nouveau partenaire"
   git push -u origin sponsors/ajout-partenaire
   ```

6. Ouvrez une **Pull Request (PR)** sur GitHub si vous travaillez sur une branche, ou fusionnez directement si vous avez les droits et que le workflow le permet.

### Méthode 2 : Mise à jour via l'interface GitHub

#### Sans Pull Request (commit direct)

1. Rendez-vous sur `https://github.com/teoli2003/SierreLions` et ouvrez le dossier `static/images/sponsors/`.
2. Téléversez le logo (idéalement en `.svg`) via **Add file > Upload files**, puis validez l'envoi.
3. Ouvrez ensuite `data/sponsors.yaml` et cliquez sur l'icône **crayon (Edit this file)** en haut à droite.
4. Ajoutez ou supprimez le bloc du sponsor en respectant l'indentation et les valeurs autorisées pour `type` et `logo`.
5. En bas de page, saisissez un message de commit, sélectionnez **Commit directly to the `main` branch** (ou la branche cible), puis cliquez sur **Commit changes**.

#### Avec Pull Request (PR)

1. Créez ou sélectionnez votre branche sur GitHub (ou travaillez depuis un *fork*).
2. Téléversez le logo dans `static/images/sponsors/` via **Add file > Upload files** sur cette branche.
3. Ouvrez `data/sponsors.yaml`, cliquez sur l'icône **crayon (Edit this file)** et effectuez vos ajouts ou retraits.
4. Cliquez sur **Commit changes...** en haut à droite.
5. Choisissez **Create a new branch for this commit and start a pull request** (ou **Propose changes** sur un *fork*).
6. Nommez la branche, renseignez le titre et la description de la PR, puis cliquez sur **Create pull request** pour relecture et fusion.
