<?php
// POST {question, task?, lang}: loads the user's sources, asks the Python AI service, saves the answer.
require __DIR__ . '/db.php';
$uid = need_login();
$b = body();
$question = trim($b['question'] ?? '');
$task = $b['task'] ?? 'chat';          // chat | summary | points | guide | quiz
$lang = ($b['lang'] ?? 'ar') === 'en' ? 'en' : 'ar';
if ($question === '' && $task === 'chat') reply(['error' => 'empty'], 400);

$st = db()->prepare('SELECT name, content FROM sources WHERE user_id = ? ORDER BY id');
$st->execute([$uid]);
$sources = $st->fetchAll();

// last 8 messages as short-term memory
$st = db()->prepare('SELECT role, content FROM messages WHERE user_id = ? AND role IN ('user','assistant') ORDER BY id DESC LIMIT 8');
$st->execute([$uid]);
$history = array_reverse($st->fetchAll());

// "learning": liked answers (and answers learned from the optional teacher) are sent to our Python engine
$st = db()->query('SELECT question, answer, intent FROM feedback_examples WHERE rating >= 0 ORDER BY id DESC LIMIT 300');
$examples = $st->fetchAll();

$payload = json_encode(compact('question', 'task', 'lang', 'sources', 'history', 'examples'), JSON_UNESCAPED_UNICODE);
$ch = curl_init(AI_URL . '/ask');
curl_setopt_array($ch, [
    CURLOPT_POST => true, CURLOPT_POSTFIELDS => $payload, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 100,
    CURLOPT_HTTPHEADER => ['Content-Type: application/json', 'X-Secret: ' . AI_SECRET],
]);
$raw = curl_exec($ch);
$code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);
if ($raw === false || $code !== 200) reply(['error' => 'ai_down', 'detail' => $code], 502);
$out = json_decode($raw, true);

$shown = $task === 'chat' ? $question : '[' . $task . ']';
$source = $out['source'] ?? 'engine';
$intent = $out['intent'] ?? 'question';
$ins = db()->prepare('INSERT INTO messages (user_id, role, content, question, intent, source) VALUES (?, ?, ?, ?, ?, ?)');
$ins->execute([$uid, 'user', $shown, null, null, null]);
$ins->execute([$uid, 'assistant', $out['answer'] ?? '', $shown, $intent, $source]);
$id = (int) db()->lastInsertId('messages_id_seq');
// an answer from the big-AI teacher is saved as something to learn from (rating 0 = learned, not yet liked)
if ($source === 'teacher' && $task === 'chat') {
    db()->prepare('INSERT INTO feedback_examples (message_id, question, answer, intent, source, rating) VALUES (?, ?, ?, ?, "teacher", 0)')
        ->execute([$id, $question, $out['answer'], 'question']);
}
$learned = (int) db()->query('SELECT COUNT(*) c FROM feedback_examples WHERE rating >= 0')->fetch()['c'];
reply(['id' => $id, 'answer' => $out['answer'] ?? '', 'quiz' => $out['quiz'] ?? null, 'source' => $source, 'intent' => $intent, 'learned' => $learned]);
