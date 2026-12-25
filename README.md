# 🎄 noel

Un cadeau s'ouvre et un sapin en sort, **directement dans le Terminal**.

## Lancer (Terminal du Mac)

```bash
curl -fsSL https://raw.githubusercontent.com/Rebere2/noel/main/noel.sh | bash
```

Avec ta propre phrase de fin :

```bash
curl -fsSL https://raw.githubusercontent.com/Rebere2/noel/main/noel.sh | bash -s -- "joyeux noël, où que tu sois."
```

- **Espace** : rejouer
- **N'importe quelle autre touche** : quitter

Rien n'est installé. La fenêtre s'agrandit pendant l'animation, puis retrouve sa taille, sa police et ses couleurs.

## Comment ça marche

- `noel.sh` : prépare la fenêtre, télécharge l'animation à la bonne taille et la joue avec `perl`, fourni avec macOS.
- `images/` : l'animation, déjà convertie en caractères colorés (▘▚▟█…), en trois tailles, en 256 couleurs ou en couleurs complètes.
- `source/` : le code qui la fabrique. `scene.html` dessine la scène 3D, `capture.py` en tire les images, `enc.c` et `pack.py` les changent en caractères.

Police manuscrite : [Homemade Apple](https://fonts.google.com/specimen/Homemade+Apple), licence Apache 2.0.
