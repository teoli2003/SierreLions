## Introduction à la maintenance de Sierre Lions

**Bienvenue dans cette documentation !**

Ce guide a été conçu pour vous accompagner pas à pas dans la compréhension et la gestion de `www.sierrelions.ch`.

Que vous souhaitiez simplement modifier un texte ou comprendre ce qui se passe « sous le capot » lorsque vous cliquez sur un bouton, ce document pose les bases nécessaires. Nous allons explorer ensemble comment fonctionne Internet, comment un outil comme **Hugo** fabrique vos pages web, et comment **Git** et **GitHub** permettent de sauvegarder et de publier automatiquement votre travail en ligne.

Aucune connaissance technique préalable n'est requise : tout est expliqué avec des métaphores du quotidien.

## Comment fonctionne un site web ?

Lorsque vous ouvrez votre navigateur (comme Chrome, Safari, Firefox ou Edge) et que vous tapez une adresse web, une chorégraphie très précise se joue en quelques fractions de seconde. Pour comprendre ce mécanisme, imaginons un restaurant.

### Le _client_ et le _serveur_ : le restaurant du Web

Dans cette analogie :

* **Votre navigateur web est le _client_** : c'est vous, assis à une table, qui souhaitez consulter un contenu.
* **L'ordinateur qui héberge le site est le _serveur_** : c'est la cuisine du restaurant. C'est un ordinateur puissant, allumé 24h/24, qui stocke tous les fichiers du site web et attend les commandes.

### La _requête HTTP_ et la _réponse HTML_ : la commande et le plat

Pour obtenir une page web, le Client et le Serveur doivent communiquer dans une langue commune. Ce protocole de communication s'appelle le **HTTP** (ou **HTTPS** lorsqu'il est sécurisé, ce qui est la norme aujourd'hui).

1. **La requête HTTP (La commande)** : Lorsque vous cliquez sur un lien, votre navigateur envoie un message au serveur à travers le réseau Internet. Ce message dit en substance : _« Bonjour, je voudrais voir la page d'accueil, s'il te plaît »_.
2. **La réponse (Le service)** : Le serveur reçoit la demande, cherche les fichiers correspondants dans sa mémoire et les renvoie vers votre ordinateur.

![Schéma du fonctionnement Client-Serveur et Requête HTTP](./client_serveur.svg)

### HTML et CSS : les ingrédients de la page web

Ce que le serveur renvoie à votre navigateur n'est pas une image figée, mais un ensemble de fichiers texte que votre navigateur va assembler pour afficher la page à l'écran. Les deux principaux langages utilisés sont :

* **Le HTML (le squelette et le contenu)** : C'est le texte brut de la page, structuré avec des étiquettes (des « balises ») qui indiquent ce qui est un titre, un paragraphe, une image ou un lien. Sans HTML, il n'y a rien à lire.
* **Le CSS (la décoration et la mise en page)** : Le HTML seul est très austère (du texte noir sur fond blanc). Le fichier CSS est la feuille de style : il indique au navigateur quelle couleur utiliser, quelle police d'écriture choisir, où placer les images ou comment adapter l'affichage sur un téléphone portable.

Une fois que votre navigateur a reçu le HTML et le CSS, il les assemble instantanément pour vous présenter le site web tel que vous le connaissez.

## Le principe d'un générateur de site statique (Hugo)

Maintenant que vous savez qu'un site web est composé de fichiers HTML et CSS, se pose une question : comment fabrique-t-on ces fichiers ?

### Site dynamique vs site statique

Il existe deux grandes familles de sites web :

1. **Les sites dynamiques (ex. WordPress)** : À chaque fois qu'un visiteur demande une page, le serveur doit la « cuisiner » à la minute. Il va chercher le texte dans une base de données, l'assemble avec le design, et l'envoie. C'est puissant, mais cela demande beaucoup de ressources au serveur et présente plus de failles de sécurité.
2. **Les sites statiques** : Toutes les pages HTML sont déjà prêtes à l'avance, comme des plats préparés et emballés. Lorsqu'un visiteur demande une page, le serveur n'a plus qu'à la lui tendre. C'est extrêmement rapide, très sécurisé et économique à héberger.

### Hugo : l'usine d'assemblage

Écrire du code HTML à la main pour des dizaines de pages serait fastidieux et source d'erreurs. C'est là qu'intervient **Hugo**, un **générateur de site statique**.

Hugo fonctionne comme une usine d'assemblage très rapide :

* D'un côté, vous lui donnez **vos textes bruts** (rédigés dans un format très simple appelé _Markdown_, sans code complexe).
* De l'autre, vous lui donnez **un thème** (des modèles de mise en page et du CSS).
* Vous lancez Hugo, et en quelques millisecondes, il fusionne vos textes et le thème pour fabriquer le site web complet (les fichiers HTML et CSS prêts à être envoyés sur un serveur).

![Principe de fonctionnement du générateur Hugo](./hugo_principe.svg)

### Anatomie d'un projet Hugo

Lorsque vous ouvrez le dossier de votre site sur votre ordinateur, vous retrouvez toujours une organisation bien précise, comparable aux différents rayons d'un atelier :

![Structure des dossiers d'un projet Hugo](./hugo_structure.svg)

* **`content/` (Le contenu)** : C'est le dossier le plus important pour vous. Il contient tous vos articles et vos pages, classés par rubriques.
* **`themes/` ou `layouts/` (L'apparence)** : Contient les modèles graphiques qui définissent à quoi ressemble le site.
* **`static/` (Les médias)** : C'est ici que l'on range les images, les logos ou les fichiers PDF à télécharger.
* **`hugo.toml` (Les réglages)** : C'est le panneau de configuration général du site (son titre, sa langue, le menu de navigation, etc.).
* **`public/` (Le résultat final)** : C'est le dossier créé automatiquement par Hugo lorsqu'il génère le site. C'est uniquement le contenu de ce dossier qui sera visible par les visiteurs sur Internet.

## Git, GitHub et la publication automatique

Avoir un site généré sur son propre ordinateur est une bonne chose, mais comment le mettre en ligne et comment collaborer sans risquer de tout casser ? C'est le rôle de **Git** et **GitHub**.

### Git : la machine à remonter le temps

**Git** est un logiciel installé sur votre ordinateur qui agit comme un système de sauvegarde ultra-intelligent (on appelle cela un _gestionnaire de versions_).

Imaginez que vous écriviez un livre et que, chaque soir, vous preniez une photo de vos pages modifiées pour garder une trace de votre avancement. Avec Git :

* Chaque sauvegarde s'appelle un **Commit** (une validation), accompagnée d'un petit message explicatif (ex. _« Correction d'une faute sur la page d'accueil »_).
* Si vous faites une erreur et effacez tout par mégarde, vous pouvez revenir en arrière à n'importe quelle sauvegarde précédente.

### GitHub : le coffre-fort en ligne

Si Git est le moteur sur votre ordinateur, **GitHub** est un site web qui sert d'entrepôt en ligne (dans le « Cloud ») pour vos fichiers gérés avec Git.

* Il permet de mettre votre travail en sécurité : si votre ordinateur tombe en panne, tout est sur GitHub.
* Il permet le travail d'équipe : plusieurs personnes peuvent récupérer le projet (on dit _Pull_), faire des modifications chez elles, et les renvoyer sur GitHub (on dit _Push_).

::: note
**Note :** La procédure détaillée pour installer et configurer Git sur un ordinateur Windows est disponible en annexe à la fin de cette documentation.
:::

### La magie de l'automatisation : le workflow « Build and Deploy »

C'est ici que tout s'assemble. Plutôt que de devoir générer le site avec Hugo sur votre ordinateur puis de transférer manuellement des centaines de fichiers sur un serveur, GitHub s'occupe de tout grâce à un robot intégré appelé **GitHub Actions**.

Ce robot suit une recette automatique nommée **Build and Deploy** (Construire et Déployer). Voici ce qui se passe à chaque fois que vous envoyez une modification sur GitHub :

![Workflow automatique Build and Deploy avec GitHub](./github_workflow.svg)

1. **Le déclenchement (Push)** : Vous modifiez un texte sur votre ordinateur et vous l'envoyez sur GitHub.
2. **L'étape « Build » (Construction)** : GitHub détecte le changement et réveille son robot. Ce robot lance Hugo dans les coulisses pour transformer vos textes en un site web complet (le fameux dossier `public/`).
3. **L'étape « Deploy » (Déploiement)** : Une fois le site fabriqué sans erreur, le robot prend ce résultat et le publie instantanément sur **GitHub Pages** (le serveur web gratuit de GitHub qui rend votre site accessible à toute la planète).

En résumé : vous n'avez qu'à vous concentrer sur l'écriture et l'envoi de vos modifications sur GitHub ; la fabrication technique et la mise en ligne se font toutes seules en une à deux minutes !
