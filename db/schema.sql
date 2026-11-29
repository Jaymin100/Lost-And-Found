CREATE DATABASE IF NOT EXISTS lost_and_found;
USE lost_and_found;

-- If you created the old tables (item_name/location/status version), drop them once:
--   DROP TABLE IF EXISTS item_history, active_items, archive_items;

CREATE TABLE IF NOT EXISTS admins (
    admin_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS active_items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    label VARCHAR(100) NOT NULL,
    description TEXT,
    type VARCHAR(50) NOT NULL,
    photo MEDIUMBLOB NULL,
    photo_mime VARCHAR(50) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_active_created (created_at)
);

CREATE TABLE IF NOT EXISTS archive_items (
    item_id INT PRIMARY KEY,
    label VARCHAR(100) NOT NULL,
    description TEXT,
    type VARCHAR(50) NOT NULL,
    photo MEDIUMBLOB NULL,
    photo_mime VARCHAR(50) NULL,
    created_at TIMESTAMP NOT NULL,
    archived_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_archive_archived (archived_at)
);
