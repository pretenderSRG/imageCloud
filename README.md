# ImageCloud

A Docker Compose application for uploading, browsing, and managing images. The Python backend stores image metadata in PostgreSQL, while Nginx serves the frontend and image files.

## Requirements

- Docker Engine with Docker Compose
- Git Bash or WSL for the manual backup and restore scripts

## Run the application

1. Copy `.env.example` to `.env`.
2. Set `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD`. Set `POSTGRES_HOST=postgres` and `POSTGRES_PORT=5432`.
3. Start the services:

   ```powershell
   docker compose up --build -d
   ```

4. Open [http://localhost](http://localhost).

Check service status and logs with:

```powershell
docker compose ps
docker compose logs -f backend
```

PostgreSQL data is stored in the `pg_data` Docker volume. `db/init.sql` initializes the schema only when PostgreSQL creates a new, empty data directory; it is not reapplied to an existing volume.

## Features and API

- `GET /api/health` — backend health check.
- `POST /api/upload` — upload an image as multipart form data in the `file` field. JPG, JPEG, PNG, and GIF files up to 5 MB are accepted. Uploading identical file contents again returns `409 Conflict`.
- `GET /api/images?page=1` — paginated image metadata.
- `GET /api/images/<id>` — image metadata; each successful request increments that record's `views`.
- `GET /api/images/popular?limit=5` — JSON list ordered by view count, highest first. The default limit is 5; accepted limits are capped at 100.
- `DELETE /api/images/<id>` — delete an image record. Its file is removed when no remaining database record references it.

Nginx serves files at `/images/<filename>`. Each request for an image file is counted through an internal backend request; requests for thumbnails count too. The `/api/images/<id>` endpoint also increments the counter.

## Backups and restore

The `backup` service runs `backups/auto_backup.sh`. It waits for the configured interval before its first backup, then creates a plain SQL dump every hour and keeps the 24 most recent dumps by default. Dumps are saved under `backups/` and are excluded from Git.

Follow automatic backup activity with:

```powershell
docker compose logs -f backup
```

To create a manual database dump, run from Git Bash or WSL:

```bash
bash backups/backup.sh
```

To restore a dump, stop the backend and pass the dump filename:

```powershell
docker compose stop backend
```

```bash
bash backups/restore.sh backup_YYYY-MM-DD_HHMMSS.sql
```

```powershell
docker compose start backend
```

**Warning:** restore executes the dump's cleanup statements against the configured database and can replace existing tables and data. Verify the selected dump before restoring.

Database dumps do not contain uploaded image files. Preserve the `images/` directory separately for a complete application backup and recovery.
