## Annexe : Rédiger en Markdown

Cette annexe décrit les conventions de rédaction des fichiers **Markdown** (`.md`) utilisés pour les pages de contenu du site **Sierre Lions** (par exemple `content/galerie.md` ou `content/equipes/nom_de_l_equipe.md`).

Le Markdown est un langage léger de balisage qui permet de mettre en forme du texte à l'aide d'une syntaxe simple et lisible directement dans un fichier texte brut (par exemple avec `#` pour les titres, `_` ou ** pour l'italique et le gras, ou `-` pour les listes). Conçu à l'origine pour faciliter l'écriture destinée au web sans avoir à rédiger du HTML lourd, comme ici avec Hugo, il est aujourd'hui largement utilisé dans la documentation technique, les forums, les outils de prise de notes et l'intelligence artificielle, car il reste facile à lire même non interprété tout en se convertissant aisément en HTML ou en d'autres formats.

### En-tête YAML (Frontmatter)

Chaque fichier Markdown commence par un bloc de métadonnées au format **YAML**, encadré par deux lignes composées de trois tirets (`---`). Ce bloc définit les propriétés de la page utilisées par **Hugo**.

Exemple tiré de la page galerie :

```yaml
---
title: "Galerie d'images"
description: "Quelques images"
layout: "gallery"
---
```

#### Champs principaux

* **`title`** : titre principal de la page, affiché par le gabarit Hugo dans l'en-tête de la page et dans les métadonnées.
* **`description`** : courte description de la page (utilisée notamment pour le référencement et les résumés).
* **`layout`** : nom du gabarit Hugo utilisé pour mettre en page le contenu (ex. `"gallery"`, `"team"`).

::: note
**Note :** Le titre de la page étant déjà défini par le champ `title` du frontmatter YAML et affiché automatiquement par Hugo, le contenu Markdown qui suit ne doit **jamais** utiliser de titre de niveau 1 (`#`).
:::

### Hiérarchie des titres

Le corps du document Markdown démarre directement au **niveau 2 (`##`)**, suivi des sous-sections de niveau 3 (`###`) et de niveau 4 (`####`) selon les besoins :

```markdown
## Titre de section principale

Texte d'introduction de la section.

### Sous-section

Détails de la sous-section.

#### Sous-sous-section

Précisions complémentaires.
```

> **Attention :** Ne sautez pas de niveau hiérarchique (par exemple, ne passez pas directement de `##` à `####` sans `###` intermédiaire) et n'utilisez pas `#` dans le corps du texte, ce dernier étant utilisé automatiquement par Hugo pour le titre de la page.

### Paragraphes et retours à la ligne

En Markdown, un **paragraphe** est constitué d'une ou plusieurs lignes consécutives de texte. Pour séparer deux paragraphes, laissez **une ligne vide** entre eux :

```markdown
Ceci est le premier paragraphe de présentation. Il peut s'étendre sur plusieurs phrases.

Ceci est un second paragraphe, séparé du précédent par une ligne vide.
```

### Mise en forme du texte (gras et italique)

Pour mettre en évidence des mots ou expressions dans un paragraphe, utilisez les syntaxes suivantes :

* **Texte en gras** : encadrez le texte avec deux astérisques (`**texte**`).
* **Texte en italique** : encadrez le texte avec un tiret bas (`_texte_`).
* **Texte en gras et italique** : combinez les deux syntaxes (`**_texte_**`).

Exemple :

```markdown
La première équipe des **Sierre Lions** évolue en _National League_.
Le match aura lieu **samedi soir** à domicile (_entrée libre_).
```

Rendu :
La première équipe des **Sierre Lions** évolue en _National League_. Le match aura lieu **samedi soir** à domicile (_entrée libre_).

### Listes

Markdown permet de structurer des énumérations à puces ou numérotées, avec prise en charge des sous-listes.

#### Listes à puces

Utilisez `-` (ou `*`) en début de ligne, suivi d'une espace. Pour imbriquer un niveau, indentez de 2 ou 4 espaces :

```markdown
- Premier élément
- Deuxième élément
  - Sous-élément A
  - Sous-élément B
- Troisième élément 
```

#### Listes numérotées

Utilisez 1., 2., etc. en début de ligne, suivi d'une espace :

```Markdown
1. Première étape
2. Deuxième étape
   1. Sous-étape détaillée
   2. Autre sous-étape
3. Troisième étape
```

::: note
**Note :** dans la plupart des rendus Markdown, la numérotation s'incrémente automatiquement même si vous répétez 1. ; garder la numérotation réelle (1., 2., 3.) reste plus lisible dans le fichier source.
:::

### Insertion d'une image avec légende

Pour insérer une image accompagnée d'une légende dans le contenu, utilisez la syntaxe Markdown standard avec un texte alternatif (qui sert de légende sous la figure lors du rendu) ou le shortcode Hugo `figure` :

#### Syntaxe Markdown standard

```markdown
![Légende descriptive de la photo](/images/exemple-photo.jpg)
```

#### Avec le shortcode Hugo `figure`

```markdown
{{< figure src="/images/exemple-photo.jpg" caption="Légende descriptive de la photo" >}}
```

::: note
**Note :** Renseignez toujours une légende claire et descriptive : elle améliore l'accessibilité du site et s'affiche automatiquement sous l'image.
:::

### Texte en petit format avec le shortcode Hugo `small`

Pour afficher une mention secondaire, une précision ou une note en petits caractères, utilisez le shortcode Hugo `small` :

```markdown
{{< small >}}Texte affiché en plus petit format.{{< /small >}}
```

Vous pouvez également y combiner la mise en gras ou en italique :

```markdown
{{< small >}}_Source : archives du club **Sierre Lions**._ {{< /small >}}
```

### Exemple complet d'un fichier Markdown

```markdown
---
title: "Galerie d'images"
description: "Quelques images"
layout: "gallery"
---

## Moments forts de la saison

Retrouvez ci-dessous une sélection de photos prises lors des rencontres des **Sierre Lions** durant la saison _2026-2027_.

### Matchs à domicile

L'ambiance à domicile reste l'un des points forts du club tout au long du championnat.

![Célébration après un but à domicile](/images/celebration.jpg)

{{< small >}}_Photographies réalisées par les bénévoles du club._ {{< /small >}}
```
