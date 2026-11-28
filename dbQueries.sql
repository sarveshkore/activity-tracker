CREATE DATABASE IF NOT EXISTS activity_tracker_db
    CHARACTER SET utf8mb4;

show databases;

USE activity_tracker_db;


CREATE TABLE IF NOT EXISTS sessions (
    session_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    started_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ended_at DATETIME NULL,
    interval_minutes SMALLINT UNSIGNED NOT NULL
) ENGINE = InnoDB;


CREATE TABLE IF NOT EXISTS activity_updates (
    update_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    session_id BIGINT UNSIGNED NOT NULL,
    prompt_due_at DATETIME NULL,
    logged_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    activity_text TEXT NOT NULL,
    category VARCHAR(50) NULL,

    CONSTRAINT fk_activity_updates_session
        FOREIGN KEY (session_id)
        REFERENCES sessions(session_id)
        ON DELETE CASCADE,

    INDEX idx_session_logged_at (session_id, logged_at)
) ENGINE = InnoDB;


DESCRIBE sessions;
DESCRIBE activity_updates;