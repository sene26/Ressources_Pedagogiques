#!/bin/bash
# Sauvegarde logique quotidienne de MariaDB (ENF-05) : cohérente sans verrouiller l'écriture
# (--single-transaction, InnoDB), avec déclencheurs, routines et événements.
# Usage : database/scripts/sauvegarder.sh            (à planifier chaque nuit, ex. cron 02:30)
# Variables : voir .env.example (MARIADB_*, BACKUP_DIR, BACKUP_RETENTION_DAYS, BACKUP_GPG_RECIPIENT)
# La copie hors site (CDC §6) est assurée par la synchronisation de BACKUP_DIR vers un second site.
set -euo pipefail

DOSSIER="${BACKUP_DIR:-./database/backups}"
RETENTION="${BACKUP_RETENTION_DAYS:-30}"
BASE="${MARIADB_DATABASE:?}"
HOTE="${MARIADB_HOST:-127.0.0.1}"
HORODATAGE="$(date -u +%Y%m%dT%H%M%SZ)"
FICHIER="${DOSSIER}/${BASE}_${HORODATAGE}.sql.gz"

mkdir -p "$DOSSIER"
umask 077

# Le mot de passe passe par un fichier d'options temporaire, jamais par la ligne de commande.
OPTIONS="$(mktemp)"
trap 'rm -f "$OPTIONS"' EXIT
printf '[client]\nuser=%s\npassword=%s\nhost=%s\nport=%s\n' \
  "${MARIADB_BACKUP_USER:?}" "${MARIADB_BACKUP_PASSWORD:?}" "$HOTE" "${MARIADB_PORT:-3306}" > "$OPTIONS"

mariadb-dump --defaults-extra-file="$OPTIONS" \
  --single-transaction --routines --triggers --events --hex-blob \
  --default-character-set=utf8mb4 --databases "$BASE" | gzip -9 > "$FICHIER"

if [[ -n "${BACKUP_GPG_RECIPIENT:-}" ]]; then
  gpg --batch --yes --encrypt --recipient "$BACKUP_GPG_RECIPIENT" --output "${FICHIER}.gpg" "$FICHIER"
  rm -f "$FICHIER"
  FICHIER="${FICHIER}.gpg"
elif [[ "${ENVIRONNEMENT:-dev}" == "prod" ]]; then
  echo "BACKUP_GPG_RECIPIENT est obligatoire en production." >&2
  rm -f "$FICHIER"
  exit 1
fi

sha256sum "$FICHIER" > "${FICHIER}.sha256"
find "$DOSSIER" -name "${BASE}_*.sql.gz*" -type f -mtime +"$RETENTION" -delete
echo "Sauvegarde créée : $FICHIER ($(du -h "$FICHIER" | cut -f1))"
