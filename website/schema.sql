-- Help Me AI database (PostgreSQL).
-- The website creates these tables by itself on the first request, so running this by hand is optional.
CREATE TABLE IF NOT EXISTS users (
  id SERIAL PRIMARY KEY,
  email VARCHAR(190) NOT NULL UNIQUE,
  pass_hash VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS sources (
  id SERIAL PRIMARY KEY,
  user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  name VARCHAR(120) NOT NULL,
  content TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS messages (
  id SERIAL PRIMARY KEY,
  user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role VARCHAR(12) NOT NULL,
  content TEXT NOT NULL,
  question TEXT NULL,
  intent VARCHAR(20) NULL,
  source VARCHAR(12) NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS feedback_examples (
  id SERIAL PRIMARY KEY,
  message_id INT NOT NULL,
  question TEXT NOT NULL,
  answer TEXT NOT NULL,
  intent VARCHAR(20) NOT NULL DEFAULT 'question',
  source VARCHAR(12) NOT NULL DEFAULT 'engine',
  rating SMALLINT NOT NULL DEFAULT 1,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
