ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user';
CREATE TABLE IF NOT EXISTS audit_log (
  id         SERIAL PRIMARY KEY,
  table_name TEXT,
  changed_at TIMESTAMPTZ DEFAULT now()
);
