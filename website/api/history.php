<?php
// GET: the user's saved chat messages.
require __DIR__ . '/db.php';
$uid = need_login();
$st = db()->prepare('SELECT id, role, content, source FROM messages WHERE user_id = ? ORDER BY id DESC LIMIT 40');
$st->execute([$uid]);
reply(['messages' => array_reverse($st->fetchAll())]);
