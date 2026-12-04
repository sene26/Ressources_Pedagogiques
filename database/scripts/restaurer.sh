#!/bin/bash
# Restaure une sauvegarde dans une base cible (par défaut : une base de vérification,
# jamais la base de production sans confirmation explicite — PM §22).
# Usage : database/scripts/restaurer.sh <fichier.sql.gz[.gpg]> [base_cible]
set -euo pipefail

FICHIER="${1:?Fichier de sauvegarde attendu}"
CIBLE="${2:-verification_restauration}"
SOURCE="${MARIADB_DATABASE:?}"

if [[ "$CIBLE" == "$SOURCE" && "${CONFIRMER_ECRASEMENT:-}" != "oui" ]]; then
  echo "Restaurer sur la base de production écrase les données : définir CONFIRMER_ECRASEMENT=oui." >&2
  exit 1
fi
if [[ -f "${FICHIER}.sha256" ]]; then
  sha256sum --check --status "${FICHIER}.sha256" || { echo "Empreinte SHA-256 incorrecte : fichier altéré." >&2; exit 1; }
fi

OPTIONS="$(mktemp)"
trap 'rm -f "$OPTIONS"' EXIT
printf '[client]\nuser=%s\npassword=%s\nhost=%s\nport=%s\n' \
  "${MARIADB_MIGRATOR_USER:-root}" "${MARIADB_MIGRATOR_PASSWORD:-${MARIADB_ROOT_PASSWORD:-}}" \
  "${MARIADB_HOST:-127.0.0.1}" "${MARIADB_PORT:-3306}" > "$OPTIONS"

lire() {
  if [[ "$FICHIER" == *.gpg ]]; then gpg --batch --decrypt "$FICHIER" | gunzip; else gunzip -c "$FICHIER"; fi
}

mariadb --defaults-extra-file="$OPTIONS" -e "CREATE DATABASE IF NOT EXISTS \`${CIBLE}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_520_ci"
# La sauvegarde contient « CREATE DATABASE / USE <source> » : on redirige vers la cible.
lire | sed -e "s/^CREATE DATABASE .*\`${SOURCE}\`.*;$//" -e "s/^USE \`${SOURCE}\`;$/USE \`${CIBLE}\`;/" \
  | mariadb --defaults-extra-file="$OPTIONS" "$CIBLE"
echo "Restauration terminée dans la base « ${CIBLE} »."
