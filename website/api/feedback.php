<?php
// POST {id, rating: 1|-1}: thumbs up/down on an answer. Good answers become examples for the AI.
require __DIR__ . '/db.php';
$uid = need_login();
$b = body();
$id = (int) ($b['id'] ?? 0);
$rating = ((int) ($b['rating'] ?? 0)) > 0 ? 1 : -1;
$st = db()->prepare("SELECT content, question, intent, source FROM messages WHERE id = ? AND user_id = ? AND role = 'assistant'");
$st->execute([$id, $uid]);
$m = $st->fetch();
if (!$m) reply(['error' => 'not_found'], 404);
db()->prepare('DELETE FROM feedback_examples WHERE message_id = ?')->execute([$id]);
// thumbs up: our engine learns this question -> answer and the intent it guessed. Thumbs down: it forgets it.
if ($rating === 1 && $m['question'] && mb_strlen($m['content']) < 1200 && in_array($m['intent'], ['question', 'summary', 'points', 'guide', 'quiz', 'greeting', 'thanks'], true)) {
    db()->prepare('INSERT INTO feedback_examples (message_id, question, answer, intent, source, rating) VALUES (?, ?, ?, ?, ?, 1)')
        ->execute([$id, $m['question'], $m['content'], $m['intent'], $m['source'] ?? 'engine']);
}
reply(['ok' => true]);
