#!/bin/bash
set -e

# Configuration
BACKUP_DIR="/home/vlsi/foodscanner_backups"
APP_DIR="/home/vlsi/foodscanner"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
RETENTION_DAYS=7

mkdir -p "$BACKUP_DIR"

echo "Starting backup at $(date)..."

# Backup Database
if [ -f "$APP_DIR/data/foodscanner.db" ]; then
    cp "$APP_DIR/data/foodscanner.db" "$BACKUP_DIR/db_backup_$TIMESTAMP.db"
    echo "Backed up database."
else
    echo "Warning: Database file not found."
fi

# Backup Uploads
if [ -d "$APP_DIR/uploads" ]; then
    tar -czf "$BACKUP_DIR/uploads_backup_$TIMESTAMP.tar.gz" -C "$APP_DIR" uploads
    echo "Backed up uploads."
else
    echo "Warning: Uploads directory not found."
fi

# Clean up old backups
echo "Cleaning up backups older than $RETENTION_DAYS days..."
find "$BACKUP_DIR" -type f -name "*.db" -mtime +$RETENTION_DAYS -delete
find "$BACKUP_DIR" -type f -name "*.tar.gz" -mtime +$RETENTION_DAYS -delete

echo "Backup completed successfully."
