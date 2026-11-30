<?php
// Live configuration. All values come from the hosting environment, never from the code.
// On Render these are set in the dashboard (Environment tab).
$dbUrl = getenv('DATABASE_URL') ?: '';
$parts = $dbUrl !== '' ? parse_url($dbUrl) : [];

define('DB_HOST', $parts['host'] ?? 'localhost');
define('DB_PORT', $parts['port'] ?? 5432);
define('DB_NAME', ltrim($parts['path'] ?? '', '/'));
define('DB_USER', $parts['user'] ?? '');
define('DB_PASS', urldecode($parts['pass'] ?? ''));

// Address of the Python AI service. It runs in the same container, so this is a local address.
define('AI_URL', getenv('AI_INTERNAL_URL') ?: 'http://127.0.0.1:5000');
define('AI_SECRET', getenv('AI_SECRET') ?: '');
