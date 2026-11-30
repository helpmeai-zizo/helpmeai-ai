<?php
// POST {action: register|login|logout|me, email, password}
require __DIR__ . '/db.php';
$b = body();
$action = $b['action'] ?? 'me';

if ($action === 'register') {
    $email = strtolower(trim($b['email'] ?? ''));
    $pass = $b['password'] ?? '';
    if (!filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($pass) < 6) reply(['error' => 'bad_input'], 400);
    $st = db()->prepare('SELECT id FROM users WHERE email = ?'); $st->execute([$email]);
    if ($st->fetch()) reply(['error' => 'exists'], 409);
    $st = db()->prepare('INSERT INTO users (email, pass_hash) VALUES (?, ?)');
    $st->execute([$email, password_hash($pass, PASSWORD_DEFAULT)]);
    $_SESSION['uid'] = (int) db()->lastInsertId('users_id_seq');
    reply(['ok' => true, 'email' => $email]);
}
if ($action === 'login') {
    $email = strtolower(trim($b['email'] ?? ''));
    $st = db()->prepare('SELECT id, pass_hash FROM users WHERE email = ?'); $st->execute([$email]);
    $u = $st->fetch();
    if (!$u || !password_verify($b['password'] ?? '', $u['pass_hash'])) reply(['error' => 'wrong'], 401);
    $_SESSION['uid'] = (int) $u['id'];
    reply(['ok' => true, 'email' => $email]);
}
if ($action === 'logout') { session_destroy(); reply(['ok' => true]); }

if (empty($_SESSION['uid'])) reply(['user' => null]);
$st = db()->prepare('SELECT email FROM users WHERE id = ?'); $st->execute([$_SESSION['uid']]);
reply(['user' => $st->fetch()['email'] ?? null]);
