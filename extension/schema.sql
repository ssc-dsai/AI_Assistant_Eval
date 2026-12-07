-- Times are UTC. Version 2: version 1 had no recommendations.
CREATE TABLE IF NOT EXISTS meta (key VARCHAR PRIMARY KEY, value VARCHAR);
CREATE TABLE IF NOT EXISTS sessions (
  id VARCHAR PRIMARY KEY, assistant VARCHAR NOT NULL, site VARCHAR NOT NULL, version VARCHAR, evaluator VARCHAR,
  rubric_commit VARCHAR, started_at TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS attempts (
  id VARCHAR PRIMARY KEY, session_id VARCHAR NOT NULL, step VARCHAR NOT NULL, sub VARCHAR NOT NULL, number INTEGER NOT NULL,
  status VARCHAR NOT NULL,            -- open, complete, na, blocked
  reason VARCHAR, prompt VARCHAR, reply VARCHAR, reply_converted BOOLEAN DEFAULT false, notes VARCHAR, score INTEGER,
  start_url VARCHAR, final_url VARCHAR, url_edited BOOLEAN DEFAULT false, url_unavailable BOOLEAN DEFAULT false,
  started_at TIMESTAMP NOT NULL, finished_at TIMESTAMP);
CREATE TABLE IF NOT EXISTS files (
  id VARCHAR PRIMARY KEY, attempt_id VARCHAR NOT NULL, name VARCHAR NOT NULL, type VARCHAR, data BLOB NOT NULL, added_at TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS attachments (
  id VARCHAR PRIMARY KEY, attempt_id VARCHAR NOT NULL, file VARCHAR NOT NULL, method VARCHAR NOT NULL, confirmed BOOLEAN, added_at TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS recommendations (
  id VARCHAR PRIMARY KEY, attempt_id VARCHAR NOT NULL, model VARCHAR NOT NULL, endpoint VARCHAR NOT NULL, prompt_version VARCHAR NOT NULL,
  score INTEGER,                      -- NULL: the model saw too little evidence
  explanation VARCHAR NOT NULL, details VARCHAR NOT NULL, created_at TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS final_scores (
  session_id VARCHAR, step VARCHAR, sub VARCHAR, score INTEGER NOT NULL, PRIMARY KEY (session_id, step, sub));
