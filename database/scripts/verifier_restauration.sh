#!/bin/bash
# Test de restauration (CDC §6, PM §18 : « une restauration permet de récupérer les données
# attendues »). Sauvegarde, restaure dans une base temporaire, puis compare pour chaque
# table le nombre de lignes et une somme de contrôle (CHECKSUM TABLE).
# Usage : database/scripts/verifier_restauration.sh   (code retour ≠ 0 en cas d'écart)
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
SOURCE="${MARIADB_DATABASE:?}"
CIBLE="verification_restauration"

export BACKUP_DIR="$(mktemp -d)"
"$ICI/sauvegarder.sh"
FICHIER="$(ls "$BACKUP_DIR"/*.sql.gz* | grep -v sha256 | head -1)"
"$ICI/restaurer.sh" "$FICHIER" "$CIBLE"

OPTIONS="$(mktemp)"
trap 'rm -f "$OPTIONS"; rm -rf "$BACKUP_DIR"' EXIT
printf '[client]\nuser=%s\npassword=%s\nhost=%s\nport=%s\n' \
  "${MARIADB_MIGRATOR_USER:-root}" "${MARIADB_MIGRATOR_PASSWORD:-${MARIADB_ROOT_PASSWORD:-}}" \
  "${MARIADB_HOST:-127.0.0.1}" "${MARIADB_PORT:-3306}" > "$OPTIONS"
sql() { mariadb --defaults-extra-file="$OPTIONS" -N -B -e "$1"; }

ecarts=0
for table in $(sql "SELECT table_name FROM information_schema.tables WHERE table_schema='${SOURCE}' AND table_type='BASE TABLE' ORDER BY 1"); do
  a="$(sql "CHECKSUM TABLE \`${SOURCE}\`.\`${table}\`" | cut -f2)"
  b="$(sql "CHECKSUM TABLE \`${CIBLE}\`.\`${table}\`" | cut -f2)"
  if [[ "$a" != "$b" ]]; then echo "ÉCART : ${table} (${a} ≠ ${b})"; ecarts=$((ecarts+1)); fi
done
tr_a="$(sql "SELECT COUNT(*) FROM information_schema.triggers WHERE trigger_schema='${SOURCE}'")"
tr_b="$(sql "SELECT COUNT(*) FROM information_schema.triggers WHERE trigger_schema='${CIBLE}'")"
[[ "$tr_a" == "$tr_b" ]] || { echo "ÉCART : déclencheurs ${tr_a} ≠ ${tr_b}"; ecarts=$((ecarts+1)); }

sql "DROP DATABASE \`${CIBLE}\`"
if [[ $ecarts -gt 0 ]]; then echo "Restauration NON conforme : ${ecarts} écart(s)."; exit 1; fi
echo "Restauration conforme : toutes les tables et déclencheurs sont identiques."
