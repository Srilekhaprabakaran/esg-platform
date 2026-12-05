CREATE TABLE IF NOT EXISTS workflows (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  objective TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'running',
  last_completed_step TEXT,
  state_json TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  finished_at TEXT
);

CREATE TABLE IF NOT EXISTS documents (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  filename TEXT NOT NULL,
  path TEXT NOT NULL,
  doc_type TEXT,
  company TEXT,
  fy TEXT,
  sha256 TEXT UNIQUE,
  pages INTEGER,
  source_type TEXT DEFAULT 'primary',
  source_url TEXT,
  retrieved_at TEXT,
  uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS agent_runs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  workflow_id INTEGER,
  agent_name TEXT NOT NULL,
  attempt INTEGER DEFAULT 1,
  status TEXT NOT NULL,
  input_json TEXT,
  output_json TEXT,
  error TEXT,
  started_at TEXT,
  ended_at TEXT,
  duration_ms INTEGER
);

CREATE TABLE IF NOT EXISTS llm_calls (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id INTEGER,
  model TEXT,
  prompt_tokens INTEGER,
  completion_tokens INTEGER,
  latency_ms INTEGER,
  cost_usd REAL,
  retries INTEGER DEFAULT 0,
  error TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS evidence (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  document_id INTEGER NOT NULL,
  metric_key TEXT,
  label TEXT,
  value REAL,
  value_text TEXT,
  unit TEXT,
  fy TEXT,
  facility TEXT,
  boundary TEXT,
  page INTEGER,
  cell TEXT,
  confidence REAL,
  source_type TEXT DEFAULT 'primary',
  actual_or_estimated TEXT DEFAULT 'actual',
  content_hash TEXT,
  snippet TEXT,
  run_id INTEGER,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (document_id) REFERENCES documents(id)
);
CREATE INDEX IF NOT EXISTS idx_evidence_metric ON evidence(metric_key, fy);
CREATE INDEX IF NOT EXISTS idx_evidence_hash ON evidence(content_hash);

CREATE TABLE IF NOT EXISTS questions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  questionnaire TEXT,
  sheet TEXT,
  row_ref INTEGER,
  text TEXT NOT NULL,
  fy_hint TEXT
);

CREATE TABLE IF NOT EXISTS answers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  workflow_id INTEGER,
  question_id INTEGER NOT NULL,
  status TEXT NOT NULL,
  answer_value REAL,
  answer_text TEXT,
  answer_unit TEXT,
  evidence_ids TEXT,
  confidence REAL,
  reasoning TEXT,
  run_id INTEGER,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (question_id) REFERENCES questions(id)
);

CREATE TABLE IF NOT EXISTS emission_factors (
  factor_id TEXT NOT NULL,
  name TEXT,
  value REAL,
  unit TEXT,
  gas_basis TEXT,
  publisher TEXT,
  source_url TEXT,
  year TEXT,
  version TEXT NOT NULL,
  retrieved_on TEXT,
  notes TEXT,
  PRIMARY KEY (factor_id, version)
);

CREATE TABLE IF NOT EXISTS unit_conversions (
  from_unit TEXT NOT NULL,
  to_unit TEXT NOT NULL,
  multiply_by REAL NOT NULL,
  basis TEXT,
  PRIMARY KEY (from_unit, to_unit)
);

CREATE TABLE IF NOT EXISTS calculations (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  workflow_id INTEGER,
  name TEXT NOT NULL,
  inputs_json TEXT,
  factor_id TEXT,
  factor_version TEXT,
  formula TEXT,
  result REAL,
  unit TEXT,
  evidence_ids TEXT,
  run_id INTEGER,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS conflicts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  workflow_id INTEGER,
  metric_key TEXT,
  fy TEXT,
  values_json TEXT,
  reason TEXT,
  status TEXT DEFAULT 'open',
  resolution TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS approvals (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  answer_id INTEGER NOT NULL,
  reviewer TEXT,
  decision TEXT,
  comment TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  workflow_id INTEGER,
  actor TEXT,
  action TEXT,
  entity TEXT,
  entity_id INTEGER,
  detail_json TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS failure_injections (
  agent_name TEXT PRIMARY KEY,
  remaining INTEGER NOT NULL
);
