#!/bin/bash
# Un cadeau s'ouvre, un sapin en sort. Tout se passe dans le Terminal, rien n'est installé.
#   curl -fsSL https://raw.githubusercontent.com/Rebere2/noel/main/noel.sh | bash
# Avec ta propre phrase de fin :
#   curl -fsSL https://raw.githubusercontent.com/Rebere2/noel/main/noel.sh | bash -s -- "joyeux noël, où que tu sois."

BASE="${NOEL_URL:-https://raw.githubusercontent.com/Rebere2/noel/main}"
FIN="merry christmas, wherever you are."
AVANT="" ETAT="" DIR="" ID=""

taille() { stty size </dev/tty 2>/dev/null || echo "24 80"; }

# AppleScript, abandonné au bout de 5 s si macOS ne répond pas
osa() {
  local f="$DIR/osa" p i
  osascript "$@" >"$f" 2>/dev/null </dev/null & p=$!
  for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
    kill -0 "$p" 2>/dev/null || { wait "$p" && cat "$f"; return; }
    sleep .25
  done
  kill "$p" 2>/dev/null; wait "$p" 2>/dev/null; return 1
}

fenetre() { osa -e 'tell application "Terminal"' -e "tell window id $ID" "$@" -e 'end tell' -e 'end tell'; }

agrandir() { # une petite police et une grande fenêtre : plus de caractères, donc plus de détails
  if [ "${TERM_PROGRAM:-}" = "Apple_Terminal" ]; then
    ID="$(osa -e 'tell application "Terminal" to return id of front window')" && [ -n "$ID" ] || return 0
    AVANT="$(fenetre -e 'set k to background color' -e 'set p to position' \
      -e 'return "" & font size & " " & number of columns & " " & number of rows & " " & item 1 of p & " " & item 2 of p & " " & item 1 of k & " " & item 2 of k & " " & item 3 of k & " " & font name')" || return 0
    local s l c large haut w h
    read -r large haut <<<"$(osa -l JavaScript -e 'ObjC.import("AppKit"); var f = $.NSScreen.mainScreen.visibleFrame.size; Math.floor(f.width) + " " + Math.floor(f.height)')"
    for s in 9 8 7 6 5; do
      read -r w h <<<"$(fenetre -e 'set background color to {0, 0, 0}' -e 'set font name to "Menlo-Regular"' -e "set font size to $s" -e 'set number of columns to 240' -e 'set number of rows to 70' \
        -e 'set position to {0, 25}' -e 'set b to bounds' -e 'return "" & ((item 3 of b) - (item 1 of b)) & " " & ((item 4 of b) - (item 2 of b))')"
      sleep .3; read -r l c <<<"$(taille)"
      [ "$l" -ge 70 ] && [ "$c" -ge 240 ] && [ "${w:-0}" -le "${large:-9999}" ] && [ "${h:-0}" -le "${haut:-9999}" ] && return 0
    done
  else
    printf '\033[8;70;240t' >/dev/tty; sleep .4
  fi
}

ranger() { # on rend le Terminal comme on l'a trouvé
  trap '' INT TERM HUP
  [ -n "$ETAT" ] && stty "$ETAT" </dev/tty 2>/dev/null
  printf '\033[0m\033[?25h\033[?1049l' >/dev/tty 2>/dev/null
  if [ -n "$AVANT" ]; then
    set -- $AVANT
    fenetre -e "set background color to {$6, $7, $8}" -e "set font name to \"${*:9}\"" -e "set font size to $1" -e "set number of columns to $2" -e "set number of rows to $3" -e "set position to {$4, $5}" >/dev/null
  fi
  [ -n "$DIR" ] && rm -rf "$DIR"
}

main() {
  [ -n "${1:-}" ] && FIN="$1"
  { : >/dev/tty; } 2>/dev/null || { echo "Lance cette commande dans une fenêtre de Terminal." >&2; exit 1; }
  command -v perl >/dev/null || { echo "perl est introuvable sur cette machine." >&2; exit 1; }
  DIR="$(mktemp -d "${TMPDIR:-/tmp}/noel.XXXXXX")" || exit 1
  trap ranger EXIT; trap 'exit 130' INT TERM HUP
  printf '🎁  Je prépare le cadeau…\n'
  agrandir

  local l c nom couleurs=256
  read -r l c <<<"$(taille)"
  if   [ "$l" -ge 70 ] && [ "$c" -ge 240 ]; then nom=grand
  elif [ "$l" -ge 45 ] && [ "$c" -ge 150 ]; then nom=moyen
  elif [ "$l" -ge 24 ] && [ "$c" -ge 80 ];  then nom=petit
  else echo "Agrandis un peu la fenêtre (80 x 24 au minimum), puis relance." >&2; exit 1; fi
  case "${COLORTERM:-}" in truecolor|24bit) couleurs=rvb;; esac

  nom="${NOEL_FILM:-$nom-$couleurs}"
  curl -fsSL "$BASE/images/$nom.gz" -o "$DIR/film.gz" || { echo "Téléchargement impossible : vérifie ta connexion." >&2; exit 1; }
  gzip -dc "$DIR/film.gz" >"$DIR/film" || exit 1
  ETAT="$(stty -g </dev/tty)"; stty -icanon -echo min 0 time 0 </dev/tty
  printf '\033[?1049h\033[?25l\033[48;5;16m\033[2J' >/dev/tty
  lecteur >"$DIR/lecteur.pl"
  perl "$DIR/lecteur.pl" "$DIR/film" "$l" "$c" "$FIN" </dev/tty >/dev/tty
}

lecteur() { cat <<'PERL'
use strict; use warnings; use Time::HiRes qw(time sleep); use Encode qw(decode encode);
my ($film, $L, $C, $fin) = @ARGV; $fin = decode('UTF-8', $fin); $fin =~ s/[\x00-\x1f\x7f-\x9f]/ /g;
open my $f, '<:raw', $film or die "film illisible\n";
my (undef, $W, $H, $n, $boucle, $fps, $debut, $rang, $col) = split ' ', <$f>;
my @img; for (1 .. $n) { read $f, my $b, 4; read $f, my $d, unpack('V', $b); push @img, $d }
my ($ox, $oy) = (int(($C - $W) / 2), int(($L - $H) / 2)); $rang += $oy; $col += $ox;
$fin = substr($fin, 0, $W - 30 > 10 ? $W - 30 : 10); my $quitter = 0; $SIG{INT} = $SIG{TERM} = $SIG{HUP} = sub { $quitter = 1 };
binmode STDOUT;
sub dire { my $s = shift; my $p = 0; while ($p < length $s) { my $k = syswrite STDOUT, $s, length($s) - $p, $p; next if !defined $k && $!{EINTR}; return $quitter = 1 unless defined $k; $p += $k } }
sub image { my $s = shift; $s =~ s/\x01(.)(.)/"\e[" . (ord($1) + $oy) . ";" . (ord($2) + $ox) . "H"/gse; $s }
my ($i, $t0, $vu, $tours) = (0, time, '', 0);
until ($quitter) {
  my $s = image($img[$i]); my $lettres = int(($i - $debut) / $fps / .055); $lettres = 999 if $tours;
  if ($tours || $i >= $debut) { # la phrase s'écrit au clavier
    my $k = $lettres < length $fin ? $lettres : length $fin; my $cur = ($k < length $fin || int(time * 1.7) % 2) ? "\e[38;5;179m█" : ' ';
    my $t = encode('UTF-8', '# ' . substr($fin, 0, $k)) . ($cur eq ' ' ? ' ' : $cur);
    if ($t ne $vu) { $vu = $t; $s .= "\e[$rang;${col}H\e[48;5;16;38;5;222m$t " }
  }
  $s .= sprintf("\e[%d;%dH\e[48;5;16;38;5;238m%s", $rang, $ox + $W - 21, 'espace : rejouer') if $i == $boucle + 1 && $W > 100;
  dire("\e[?2026h$s\e[?2026l") if length $s;
  $i++; if ($i >= $n) { $i = $boucle + 1; $tours++ }
  my $w = $t0 += 1 / $fps; my $r = $w - time; if ($r > 0) { sleep $r } elsif ($r < -.4) { $t0 = time - .4 }
  if (sysread STDIN, my $k, 16) { if ($k =~ / /) { dire("\e[48;5;16m\e[2J"); ($i, $t0, $vu, $tours) = (0, time, '', 0) } else { $quitter = 1 } }
}
PERL
}

main "$@"
