# 🎄 noel

Un cadeau s'ouvre, un sapin en sort. Animation 3D temps réel écrite à la main en WebGL 2, sans aucune dépendance.

## Lancer (Terminal du Mac)

```bash
curl -fsSL https://raw.githubusercontent.com/Rebere2/noel/main/noel.sh | bash
```

Avec tes propres mots (ligne 1, ligne 2, phrase de fin) :

```bash
curl -fsSL https://raw.githubusercontent.com/Rebere2/noel/main/noel.sh | bash -s -- "pour toi" "mon amour" "joyeux noël, où que tu sois."
```

Rien n'est installé : la page est téléchargée dans un dossier temporaire, puis ouverte dans le navigateur.

- **Espace** : rejouer
- **Glisser** : tourner autour
- **F** : plein écran

## Fichiers

- `index.html` : toute l'animation (le code qui défile à l'écran est le vrai code du sapin)
- `noel.sh` : télécharge et ouvre la page

Police manuscrite : [Homemade Apple](https://fonts.google.com/specimen/Homemade+Apple), licence Apache 2.0.
