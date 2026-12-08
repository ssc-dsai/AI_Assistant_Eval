-- Times are UTC. Version 1 had no recommendations, version 2 no chats, version 3 no timings, version 4 no checks and drafts.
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
CREATE TABLE IF NOT EXISTS chats (     -- every chat from which a reply was pasted; some sub-tests use several
  attempt_id VARCHAR, url VARCHAR, added_at TIMESTAMP NOT NULL, PRIMARY KEY (attempt_id, url));
CREATE TABLE IF NOT EXISTS recommendations (
  id VARCHAR PRIMARY KEY, attempt_id VARCHAR NOT NULL, model VARCHAR NOT NULL, endpoint VARCHAR NOT NULL, prompt_version VARCHAR NOT NULL,
  score INTEGER,                      -- NULL only in rows from prompt versions 1 and 2, where the model could withhold a score
  explanation VARCHAR NOT NULL, details VARCHAR NOT NULL, created_at TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS timings (   -- one row for each timed run of an attempt
  id VARCHAR PRIMARY KEY, attempt_id VARCHAR NOT NULL,
  started_by VARCHAR NOT NULL,        -- attach, copy, manual
  started_at TIMESTAMP NOT NULL,
  sent_at TIMESTAMP,                  -- the user's last click or Enter in the page of the assistant before the end, if the panel saw it
  ended_at TIMESTAMP,                 -- NULL: the run is going on
  seconds DOUBLE,                     -- measured, from started_at to ended_at
  corrected DOUBLE,                   -- the assessor's value, if it differs
  stopped_by VARCHAR);                -- auto, paste, manual, complete
CREATE TABLE IF NOT EXISTS checks (    -- the rows of a checklist that are filled in
  attempt_id VARCHAR, item INTEGER,   -- the row of the checklist in answer-key/, from 1
  what VARCHAR NOT NULL,
  result VARCHAR,                     -- pass, fail, not present
  seen VARCHAR,                       -- the wording in the interface
  picture VARCHAR,                    -- the file that shows it, if a model drafted the row
  drafted VARCHAR,                    -- what the model said, as JSON; NULL if the assessor filled in the row
  confirmed BOOLEAN NOT NULL,         -- false: a draft that the assessor has not checked
  PRIMARY KEY (attempt_id, item));
CREATE TABLE IF NOT EXISTS drafts (    -- every request to draft a checklist from pictures
  id VARCHAR PRIMARY KEY, attempt_id VARCHAR NOT NULL, model VARCHAR NOT NULL, endpoint VARCHAR NOT NULL, prompt_version VARCHAR NOT NULL,
  pictures VARCHAR NOT NULL,          -- JSON: each picture of the attempt, and whether it was sent
  other VARCHAR NOT NULL,             -- JSON: text outside the checklist that the model noticed
  created_at TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS final_scores (
  session_id VARCHAR, step VARCHAR, sub VARCHAR, score INTEGER NOT NULL, PRIMARY KEY (session_id, step, sub));
