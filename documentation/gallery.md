## Gestion de la galerie photos

Cette section explique comment ajouter ou retirer des photos dans la galerie du site **Sierre Lions**.

Toutes les images de la galerie sont centralisées dans le répertoire `assets/images/galerie/`. Lors de la génération du site, **Hugo** redimensionne et optimise automatiquement chaque photo aux formats d'affichage et de vignettes adaptés.

### Règles de préparation et de nommage des images

Avant d'ajouter de nouvelles photos dans `assets/images/galerie/`, respectez impérativement les règles suivantes :

* **Haute résolution** : fournissez des images en haute résolution. Hugo se charge de générer les variantes redimensionnées et les vignettes ; partir d'un fichier trop petit dégraderait la qualité d'affichage.
* **Ordre d'affichage (ordre lexicographique inverse)** : Hugo affiche les images de la galerie en les triant par **ordre alphabétique/lexicographique inverse** de leur nom de fichier (par exemple `photo0012.jpg` apparaît avant `photo0011.jpg`, qui apparaît avant `photo0001.jpg`).
* **Format de nom recommandé** : utilisez un préfixe fixe suivi d'un compteur numérique sur 4 chiffres, par exemple :

```text
photo0001.jpg
photo0002.jpg
photo0003.jpg
```

::: note
**Note :** L'utilisation d'un compteur à 4 chiffres avec zéros initiaux (`0001`, `0002`, …, `0010`) garantit un tri lexicographique cohérent au-delà de 9 ou 99 photos. Pour qu'une nouvelle série de photos s'affiche en premier en haut de la galerie, attribuez-leur des numéros supérieurs aux fichiers déjà présents dans `assets/images/galerie/`.
:::

### Ajouter des images à la galerie

1. Vérifiez le dernier numéro utilisé dans `assets/images/galerie/` (par exemple `photo0045.jpg`).
2. Renommez vos nouvelles photos haute résolution en incrémentant le compteur (`photo0046.jpg`, `photo0047.jpg`, etc.).
3. Placez les fichiers dans le dossier `assets/images/galerie/`.

> **Attention :** Ne placez pas les images de la galerie dans `static/` : elles doivent impérativement se trouver dans `assets/images/galerie/` pour être traitées par le pipeline de ressources Hugo (redimensionnement et création des vignettes).

### Retirer des images de la galerie

Pour supprimer définitivement une ou plusieurs photos de la galerie :

1. Supprimez les fichiers correspondants dans `assets/images/galerie/`.
2. Il n'est pas nécessaire de renuméroter les fichiers restants : l'ordre lexicographique inverse reste valide même s'il existe un trou dans la numérotation.

### Méthode 1 : Mise à jour en local (Git)

1. Récupérez la dernière version du dépôt :

```bash
git switch main
git pull
```

2. _(Optionnel mais recommandé)_ Créez une branche dédiée :

```bash
git checkout -b gallery/ajout-photos
```

3. Ajoutez ou supprimez les fichiers image dans `assets/images/galerie/` en respectant le format `photo0001.jpg` et la haute résolution.
4. Contrôlez le rendu en local avec Hugo si disponible, puis validez et poussez vos modifications :

```bash
git add assets/images/galerie/
git commit -m "Mise à jour de la galerie photos"
git push
```

### Méthode 2 : Mise à jour via l'interface GitHub

1. Ouvrez le dépôt sur **GitHub** et naviguez jusqu'au dossier `assets/images/galerie/`.
2. Pour **ajouter** des photos : cliquez sur **Add file** > **Upload files**, déposez vos images haute résolution déjà renommées au format `photo0001.jpg`, puis validez le commit.
3. Pour **retirer** une photo : ouvrez le fichier concerné dans `assets/images/galerie/`, cliquez sur l'icône de corbeille (**Delete this file**), puis validez le commit.

### 4. Vérification

1. Vérifiez que tous les fichiers ajoutés se trouvent bien dans `assets/images/galerie/` et respectent la convention `photoXXXX.jpg`.
2. Assurez-vous que les nouvelles photos apparaissent en tête de la galerie (du numéro le plus élevé au plus bas) et que leurs vignettes sont correctement générées après le build Hugo.
