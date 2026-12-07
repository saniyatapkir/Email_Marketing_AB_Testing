CREATE DATABASE IF NOT EXISTS hillstrom_ab_testing;
USE hillstrom_ab_testing;

CREATE TABLE IF NOT EXISTS hillstrom_customers (
    recency SMALLINT UNSIGNED NOT NULL,
    history_segment VARCHAR(40) NOT NULL,
    history DECIMAL(12, 2) NOT NULL,
    mens TINYINT UNSIGNED NOT NULL,
    womens TINYINT UNSIGNED NOT NULL,
    zip_code VARCHAR(20) NOT NULL,
    newbie TINYINT UNSIGNED NOT NULL,
    channel VARCHAR(20) NOT NULL,
    segment VARCHAR(20) NOT NULL,
    visit TINYINT UNSIGNED NOT NULL,
    conversion TINYINT UNSIGNED NOT NULL,
    spend DECIMAL(12, 2) NOT NULL
) ENGINE=InnoDB;
