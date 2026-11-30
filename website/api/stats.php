<?php
// GET/POST: how many answers the AI has learned so far (liked answers + teacher answers it saved).
require __DIR__ . '/db.php';
need_login();
$n = (int) db()->query('SELECT COUNT(*) c FROM feedback_examples WHERE rating >= 0')->fetch()['c'];
reply(['learned' => $n]);
