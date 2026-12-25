#!/bin/bash
# Un cadeau, un sapin. Rien n'est installé : une page est téléchargée puis ouverte dans le navigateur.
#   curl -fsSL https://raw.githubusercontent.com/Rebere2/noel/main/noel.sh | bash
# Avec tes mots :
#   curl -fsSL https://raw.githubusercontent.com/Rebere2/noel/main/noel.sh | bash -s -- "ligne 1" "ligne 2" "phrase de fin"
set -euo pipefail

main() {
  local base="${NOEL_URL:-https://raw.githubusercontent.com/Rebere2/noel/main}"
  local dir page
  dir="$(mktemp -d "${TMPDIR:-/tmp}/noel.XXXXXX")"
  page="$dir/noel.html"

  printf '🎁  Je prépare le cadeau…\n'
  curl -fsSL "$base/index.html" -o "$dir/page.html" || { echo "Téléchargement impossible : vérifie ta connexion." >&2; exit 1; }

  if [ "$#" -gt 0 ]; then
    {
      printf '<!doctype html><meta charset="utf-8"><script>window.NOEL={l1:"%s",l2:"%s"' "$(js "$1")" "$(js "${2:-}")"
      if [ -n "${3:-}" ]; then printf ',fin:"%s"' "$(js "$3")"; fi
      printf '}</script>\n'
      cat "$dir/page.html"
    } > "$page"
  else
    mv "$dir/page.html" "$page"
  fi

  if command -v open >/dev/null 2>&1; then open "$page"
  elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$page"
  else echo "Ouvre ce fichier : $page"; fi
  printf '🎄  Joyeux Noël !  (espace : rejouer, glisser : tourner, F : plein écran)\n'
}

js() { # rend un texte sûr à l'intérieur d'une chaîne JavaScript
  printf '%s' "$1" | tr '\n\r' '  ' | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g' -e 's/</\\u003c/g'
}

main "$@"
