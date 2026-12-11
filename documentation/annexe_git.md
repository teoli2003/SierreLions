## Annexe : Installer et configurer Git sur Windows

Cette annexe vous guide étape par étape pour installer **Git** sur un ordinateur Windows et le relier à votre compte **GitHub**. Une fois cette opération réalisée (elle ne se fait qu'une seule fois), vous pourrez sauvegarder et publier vos modifications sur votre site web en toute simplicité.

### Étape 1 : Télécharger le programme d'installation

1. Ouvrez votre navigateur web (Chrome, Edge, Firefox...).
2. Rendez-vous sur le site officiel de Git : **[https://git-scm.com/download/win](https://git-scm.com/download/win)**.
3. Le téléchargement devrait démarrer automatiquement (sinon, cliquez sur le lien **"Click here to download"** en haut de la page, généralement la version *64-bit Git for Windows Setup*).

### Étape 2 : Installer Git sur votre ordinateur

1. Ouvrez votre dossier **Téléchargements** et double-cliquez sur le fichier que vous venez de récupérer (il s'appelle quelque chose comme `Git-2.xx.x-64-bit.exe`).
2. Windows va vous demander si vous autorisez cette application à apporter des modifications à votre appareil : cliquez sur **Oui**.
3. L'assistant d'installation s'ouvre. Il contient beaucoup d'écrans avec des options techniques, mais **vous n'avez pas besoin de vous en soucier** :
   * Cliquez sur **Next** (Suivant) sur tous les écrans en conservant les choix par défaut.
   * Sur le dernier écran, cliquez sur **Install** (Installer).
4. Patientez quelques instants pendant la copie des fichiers, puis cliquez sur **Finish** (Terminer).

### Étape 3 : Vérifier l'installation et se présenter à Git

Pour que Git puisse enregistrer vos modifications (les *Commits*), il doit savoir qui vous êtes (votre nom et votre adresse e-mail). Cela permet d'indiquer dans l'historique qui a fait quelle modification.

1. Cliquez sur le menu **Démarrer** de Windows (l'icône Windows en bas à gauche ou au centre de votre barre des tâches).
2. Tapez **Git Bash** au clavier et appuyez sur la touche **Entrée**.
3. Une fenêtre noire s'ouvre : c'est un terminal de commandes. Ne soyez pas intimidé, vous n'avez que trois petites lignes à copier-coller !

#### Vérifier que Git répond bien

Tapez la commande suivante et appuyez sur **Entrée** :

```bash
git --version
```

Si une ligne du type `git version 2.47.0.windows.1` s'affiche, tout fonctionne parfaitement !

#### Enregistrer votre nom et votre e-mail

Tapez les deux commandes suivantes l'une après l'autre (en remplaçant les informations entre guillemets par les vôtres, et en utilisant **la même adresse e-mail que celle de votre compte GitHub**) :

```bash
git config --global user.name "Votre Prénom Nom"
```

```bash
git config --global user.email "votre.email@exemple.com"
```

::: note
**Note :** Si le terminal ne répond rien et affiche simplement une nouvelle ligne vide, c'est tout à fait normal : cela signifie que la commande a réussi.
:::

### Étape 4 : Récupérer le projet et se connecter à GitHub

Pour récupérer le projet sur votre ordinateur et établir la connexion avec GitHub, ouvrez **Git Bash** dans le dossier où vous souhaitez enregistrer le site (par exemple votre dossier *Documents*, en faisant un clic droit dans le dossier puis **Open Git Bash here**).

Tapez ensuite la commande complète suivante et appuyez sur **Entrée** :

```bash
git clone https://github.com/teoli2003/SierreLions.git
```

La toute première fois que vous exécutez cette commande (ou lors d'un futur envoi avec `git push`), une fenêtre **GitHub** va s'ouvrir automatiquement par-dessus votre écran :

1. Cliquez sur le bouton bleu **Sign in with your browser** (Se connecter avec votre navigateur).
2. Votre navigateur web s'ouvre et vous demande d'autoriser *Git Credential Manager* à accéder à votre compte.
3. Cliquez sur le bouton vert **Authorize git-ecosystem**.

C'est terminé ! Le dossier `SierreLions` est maintenant téléchargé sur votre ordinateur et Windows a mémorisé votre autorisation de manière sécurisée. Vous n'aurez plus jamais besoin de retaper votre mot de passe pour mettre à jour votre site web.

---

### Étape 5 : Mettre à jour le projet depuis GitHub

Si des modifications ont été publiées sur GitHub (par vous depuis un autre ordinateur ou par un collaborateur), vous devez mettre à jour votre dossier local avant de commencer à travailler.

Pour cela, ouvrez **Git Bash** directement à l'intérieur de votre dossier `SierreLions` (clic droit dans le dossier > **Open Git Bash here**), puis choisissez l'un des deux cas suivants :

#### Cas 1 : Aucun fichier n'a été modifié sur votre ordinateur (Cas standard)

Si vous n'avez fait aucun changement localement depuis votre dernière synchronisation, il vous suffit de récupérer les nouveautés avec la commande :

```bash
git pull
```

Vos fichiers locaux sont maintenant parfaitement à jour avec la version en ligne.

#### Cas 2 : Des fichiers ont été modifiés localement, mais vous souhaitez les écraser

Si vous avez fait des tests ou des modifications sur votre ordinateur dont **vous n'avez plus besoin** (et que vous acceptez de perdre définitivement), Git risque de bloquer le `git pull` classique pour vous protéger. 

Pour forcer votre dossier local à redevenir exactement identique à la version en ligne sur GitHub, exécutez ces deux commandes l'une après l'autre :

```bash
git fetch origin
```

```bash
git reset --hard origin/main
```

::: warning
**Attention :** La commande `git reset --hard` supprime définitivement toutes vos modifications locales non sauvegardées. N'utilisez cette méthode que si vous êtes certain de vouloir repartir sur une base propre identique à GitHub.
:::