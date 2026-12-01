#!/bin/sh
# Backs up the Natyarasa database at start-up and then every 24 hours, keeping
# BACKUP_KEEP_DAYS days of dumps. Connection details come from the PG* env vars.
# Restoring and moving to another machine: see "Backups" in README.md.
dir="${1:-/backups}"
keep_days="${BACKUP_KEEP_DAYS:-30}"
umask 077  # dumps hold student records and password hashes

while true; do
  file="$dir/natyarasa-$(date -u +%Y%m%d-%H%M%S).dump"
  # Write under a temporary name so a failed dump never looks like a backup.
  if pg_dump --format=custom --file="$file.partial"; then
    mv "$file.partial" "$file"
    echo "Backup written: $file"
    # Prune only after a good dump, so failures never eat the last good backups.
    find "$dir" -name 'natyarasa-*.dump' -mtime +"$keep_days" -delete
  else
    rm -f "$file.partial"
    echo "Backup FAILED at $(date -u)" >&2
  fi
  sleep 86400
done
