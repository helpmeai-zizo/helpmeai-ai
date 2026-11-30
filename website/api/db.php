<?php
// Shared helpers: database connection, table setup, JSON replies, login check.
require __DIR__ . '/config.php';
session_start();
header('Content-Type: application/json; charset=utf-8');

function db(): PDO {
    static $pdo = null;
    if ($pdo === null) {
        $pdo = new PDO('pgsql:host=' . DB_HOST . ';port=' . DB_PORT . ';dbname=' . DB_NAME, DB_USER, DB_PASS,
            [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
        ensure_schema($pdo);
    }
    return $pdo;
}

// Creates the tables on first use, so a fresh database works with no manual setup.
function ensure_schema(PDO $pdo): void {
    $pdo->exec("CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        email VARCHAR(190) NOT NULL UNIQUE,
        pass_hash VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)");
    $pdo->exec("CREATE TABLE IF NOT EXISTS sources (
        id SERIAL PRIMARY KEY,
        user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        name VARCHAR(120) NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)");
    $pdo->exec("CREATE TABLE IF NOT EXISTS messages (
        id SERIAL PRIMARY KEY,
        user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        role VARCHAR(12) NOT NULL,
        content TEXT NOT NULL,
        question TEXT NULL,
        intent VARCHAR(20) NULL,
        source VARCHAR(12) NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)");
    $pdo->exec("CREATE TABLE IF NOT EXISTS feedback_examples (
        id SERIAL PRIMARY KEY,
        message_id INT NOT NULL,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        intent VARCHAR(20) NOT NULL DEFAULT 'question',
        source VARCHAR(12) NOT NULL DEFAULT 'engine',
        rating SMALLINT NOT NULL DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)");
}

function reply($data, int $code = 200): void { http_response_code($code); echo json_encode($data, JSON_UNESCAPED_UNICODE); exit; }
function body(): array { return json_decode(file_get_contents('php://input'), true) ?? []; }
function need_login(): int {
    if (empty($_SESSION['uid'])) reply(['error' => 'login'], 401);
    return (int) $_SESSION['uid'];
}
