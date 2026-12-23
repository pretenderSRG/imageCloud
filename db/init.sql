CREATE TABLE IF NOT EXISTS images (
    id                  SERIAL      PRIMARY KEY,
    filename            TEXT        NOT NULL,
    original_name       TEXT        NOT NULL,
    size                INTEGER     NOT NULL,
    upload_time         TIMESTAMP   DEFAULT CURRENT_TIMESTAMP,
    file_type           TEXT        NOT NULL,
    image_hash          VARCHAR(64) NOT NULL,
    views               INTEGER     NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_images_image_hash ON images (image_hash);
