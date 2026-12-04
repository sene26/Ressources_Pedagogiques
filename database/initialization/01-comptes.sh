#!/bin/bash
# Exécuté une seule fois par l'image officielle MariaDB, à la création du volume.
# Comptes à privilèges limités (PM §16) :
#   - migrateur  : DDL sur la base applicative (migrations Django) et bases test_* (tests)
#   - application: lecture/écriture des données, aucun DDL, pas de DROP (donc pas de TRUNCATE)
#   - sauvegarde : privilèges nécessaires à mariadb-dump / mariadb-backup
# Les mots de passe viennent de l'environnement ; ils ne doivent pas contenir d'apostrophe.
set -euo pipefail

: "${MARIADB_DATABASE:?}" "${MARIADB_APP_USER:?}" "${MARIADB_APP_PASSWORD:?}"
: "${MARIADB_MIGRATOR_USER:?}" "${MARIADB_MIGRATOR_PASSWORD:?}"
: "${MARIADB_BACKUP_USER:?}" "${MARIADB_BACKUP_PASSWORD:?}"

for valeur in "$MARIADB_APP_PASSWORD" "$MARIADB_MIGRATOR_PASSWORD" "$MARIADB_BACKUP_PASSWORD"; do
  if [[ "$valeur" == *"'"* ]]; then
    echo "Un mot de passe contient une apostrophe : refusé." >&2
    exit 1
  fi
done

mariadb --protocol=socket -uroot -p"${MARIADB_ROOT_PASSWORD}" <<SQL
CREATE DATABASE IF NOT EXISTS \`${MARIADB_DATABASE}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_520_ci;

CREATE USER IF NOT EXISTS '${MARIADB_MIGRATOR_USER}'@'%' IDENTIFIED BY '${MARIADB_MIGRATOR_PASSWORD}';
GRANT ALL PRIVILEGES ON \`${MARIADB_DATABASE}\`.* TO '${MARIADB_MIGRATOR_USER}'@'%';
GRANT ALL PRIVILEGES ON \`test\_%\`.* TO '${MARIADB_MIGRATOR_USER}'@'%';

CREATE USER IF NOT EXISTS '${MARIADB_APP_USER}'@'%' IDENTIFIED BY '${MARIADB_APP_PASSWORD}';
GRANT SELECT, INSERT, UPDATE, DELETE, EXECUTE, LOCK TABLES ON \`${MARIADB_DATABASE}\`.* TO '${MARIADB_APP_USER}'@'%';

CREATE USER IF NOT EXISTS '${MARIADB_BACKUP_USER}'@'%' IDENTIFIED BY '${MARIADB_BACKUP_PASSWORD}';
GRANT SELECT, SHOW VIEW, TRIGGER, EVENT, LOCK TABLES, RELOAD, PROCESS, BINLOG MONITOR ON *.* TO '${MARIADB_BACKUP_USER}'@'%';

FLUSH PRIVILEGES;
SQL

echo "Comptes MariaDB créés : migrateur, application, sauvegarde."
