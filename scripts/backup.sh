#!/usr/bin/env bash

set -Eeuo pipefail

umask 077

DATE=$(date -u +%Y-%m-%d_%H-%M-%S)

BACKUP_ROOT="/data/backups/daily"

BACKUP_DIR="$BACKUP_ROOT/$DATE"

PROJECT="/home/ubuntu/agentic-rag"

DB_CONTAINER="rag-postgres"

DB_USER="raguser"

DB_NAME="ragdb"

mkdir -p "$BACKUP_DIR"

echo "[$(date)] Starting backup"

# PostgreSQL backup
docker exec "$DB_CONTAINER" \
    pg_dump \
    -U "$DB_USER" \
    -d "$DB_NAME" \
    -Fc \
    --no-owner \
    --no-acl \
    > "$BACKUP_DIR/ragdb.dump"

# Verify backup archive
test -s "$BACKUP_DIR/ragdb.dump"

docker exec -i "$DB_CONTAINER" \
    pg_restore --list \
    < "$BACKUP_DIR/ragdb.dump" \
    > /dev/null

echo "Database backup completed"

# Original document backup
tar -czf "$BACKUP_DIR/documents.tar.gz" \
    -C /data documents

echo "Document backup completed"

# Application source backup
tar \
    --exclude='.venv' \
    --exclude='.env' \
    --exclude='.env.*' \
    --exclude='.git' \
    --exclude='node_modules' \
    --exclude='__pycache__' \
    --exclude='*.bak' \
    --exclude='*.log' \
    -czf "$BACKUP_DIR/application.tar.gz" \
    -C "$PROJECT" .

echo "Application backup completed"

# Generate checksums
(
    cd "$BACKUP_DIR"

    sha256sum \
        ragdb.dump \
        documents.tar.gz \
        application.tar.gz \
        > SHA256SUMS
)

echo "Checksums generated"

# Upload to S3 when configured
if [[ -f "$HOME/.rag-backup.conf" ]]; then

    source "$HOME/.rag-backup.conf"

    aws s3 cp \
        "$BACKUP_DIR/" \
        "s3://${S3_BUCKET}/daily/${DATE}/" \
        --recursive \
        --only-show-errors \
        --sse AES256

    echo "S3 upload completed"

fi

# Remove old local backups
find "$BACKUP_ROOT" \
    -mindepth 1 \
    -maxdepth 1 \
    -type d \
    -mtime +6 \
    -exec rm -rf -- {} +

echo "[$(date)] Backup completed successfully"
