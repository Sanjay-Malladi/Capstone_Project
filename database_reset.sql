-- OPTIONAL DESTRUCTIVE RESET: this permanently deletes all data in cloud225_db.
-- Use only if you intentionally want a completely fresh capstone database.
-- Run in MySQL Workbench after backing up any data you need.
DROP DATABASE IF EXISTS cloud225_db;
CREATE DATABASE cloud225_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
USE cloud225_db;
-- Application tables are created automatically when the FastAPI backend starts.
SHOW TABLES;
