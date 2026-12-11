# Sierre Lions

Structure de site statique généré par Hugo, HTML/templates et fichier CSS unique.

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

## Hosting

Le site est généré et hosté sur GitHub et public sous `https://www.sierrelions.ch/`

## Structure

- `assets/` : image et autres assets utilisés pour générer le site (principalement les images de la galerie )
- `content/` : contenus des pages en Markdown + FrontMatter.
- `content/equipes/`: contenus des pages d'équipes (en Markdown + FrontMatter)
- `data/` : les données (sponsors, news, teams) en YAML.
- `documentation/`: fichier pour générar la documentation
- `layouts/` : HTML/templates Hugo.
- `layouts/partials/` : éléments réutilisés (header/footer/cards/...).
- `scripts/`: scripts utilisés par les workflows pour valider les fichiers yaml et pour obtenir des informations de Swiss Street Hockey
- `static/` : fichiers directement ajoutés au site sans modification (hors minify, éventuellement)
- `static/css/style.css` : feuille CSS unique.
- `static/images/` : logo et photos.
- `hugo*.toml` : fichiers de configuration pour le générateur de fichiers statique Hugo.
- `README.md`: ce fichier.
- `.github/workflows`: configuration de l'automation de GitHub.
