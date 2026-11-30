<?php
// POST {action: list|add|delete, name, text, id}
require __DIR__ . '/db.php';
$uid = need_login();
$b = body();
$action = $b['action'] ?? 'list';

if ($action === 'add') {
    $text = trim($b['text'] ?? '');
    if ($text === '') reply(['error' => 'empty'], 400);
    $name = trim($b['name'] ?? '') ?: 'Source';
    $st = db()->prepare('INSERT INTO sources (user_id, name, content) VALUES (?, ?, ?)');
    $st->execute([$uid, mb_substr($name, 0, 120), mb_substr($text, 0, 200000)]);
}
if ($action === 'delete') {
    $st = db()->prepare('DELETE FROM sources WHERE id = ? AND user_id = ?');
    $st->execute([(int) ($b['id'] ?? 0), $uid]);
}
$st = db()->prepare('SELECT id, name, CHAR_LENGTH(content) AS chars FROM sources WHERE user_id = ? ORDER BY id');
$st->execute([$uid]);
reply(['sources' => $st->fetchAll()]);
