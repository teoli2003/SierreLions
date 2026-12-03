# Sierre Lions — site Hugo

Structure de site statique Hugo, HTML/templates et un fichier CSS unique.

## Prérequis
- Hugo (version récente, idéalement Extended, même si aucun module CSS n'est utilisé)

## Lancer en local
Depuis ce dossier :

```bash
hugo server -D
```

Puis ouvrir l'adresse indiquée par Hugo (généralement http://localhost:1313/).

## Générer le site
```bash
hugo
```
Le site généré se trouve dans `public/`.

## Structure
- `content/` : contenus des pages en Markdown + front matter.
- `layouts/` : HTML/templates Hugo.
- `layouts/partials/` : éléments réutilisés (header/footer/cards).
- `static/css/style.css` : feuille CSS unique.
- `static/images/` : logo et photos.
- `data/` : exemples de données (sponsors).

## À personnaliser
- Remplacer les placeholders de matchs, résultats, classement, contact et sponsors.
- Ajouter les photos dans `static/images/` puis renseigner leurs chemins dans le front matter.
- Les liens de navigation vers les équipes sont déjà prévus.
- Le classement et les informations de match sont édités manuellement pour cette première version.

Pas de framework CSS ni de JavaScript requis.
