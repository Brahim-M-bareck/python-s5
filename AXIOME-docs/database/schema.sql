-- AXIOME 1.1 : DDL de conception, pas migration de production.
-- Exécution documentaire isolée : voir VALIDATION.txt. Aucun moteur implémenté.
CREATE TABLE games (
 id uuid PRIMARY KEY, player_role text NOT NULL CHECK(player_role IN ('victor','lena','adrian','emma')),
 phase text NOT NULL CHECK(phase IN ('PLANNING','RESOLVING','FINISHED')),
 state_version bigint NOT NULL DEFAULT 0 CHECK(state_version >= 0),
 coordination_version bigint NOT NULL DEFAULT 0 CHECK(coordination_version >= 0),
 engine_version text NOT NULL, content_version text NOT NULL,
 snapshot jsonb NOT NULL CHECK(jsonb_typeof(snapshot)='object'),
 CHECK(snapshot ?& ARRAY['snapshot_schema_version','game_id','state_version','engine_version','content_version']),
 CHECK(snapshot->'snapshot_schema_version' = '1'::jsonb),
 CHECK(coalesce(snapshot->>'game_id' = id::text, false)),
 CHECK(snapshot->'state_version' = to_jsonb(state_version)),
 CHECK(coalesce(snapshot->>'engine_version' = engine_version, false)),
 CHECK(coalesce(snapshot->>'content_version' = content_version, false)),
 internal_cursor bigint NOT NULL DEFAULT 0 CHECK(internal_cursor>=0),
 public_cursor bigint NOT NULL DEFAULT 0 CHECK(public_cursor>=0),
 created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE game_sessions (
 game_id uuid PRIMARY KEY REFERENCES games(id) ON DELETE CASCADE,
 token_hash bytea NOT NULL UNIQUE CHECK(octet_length(token_hash)=32),
 revoked_at timestamptz
);
CREATE TABLE turn_jobs (
 id uuid PRIMARY KEY, game_id uuid NOT NULL REFERENCES games(id) ON DELETE CASCADE,
 turn_number int NOT NULL CHECK(turn_number>0), expected_version bigint NOT NULL CHECK(expected_version>=0),
 idempotency_key uuid NOT NULL, payload_hash bytea NOT NULL CHECK(octet_length(payload_hash)=32),
 player_plan jsonb NOT NULL CHECK(jsonb_typeof(player_plan)='object'),
 ack jsonb NOT NULL CHECK(jsonb_typeof(ack)='object'),
 accepted_at timestamptz NOT NULL DEFAULT now(),
 decision_deadline_at timestamptz NOT NULL,
 status text NOT NULL CHECK(status IN ('PENDING','RUNNING','DONE','ERROR')),
 lease_until timestamptz, fence bigint NOT NULL DEFAULT 0 CHECK(fence>=0),
 claim_count integer NOT NULL DEFAULT 0 CHECK(claim_count>=0),
 max_claims integer NOT NULL DEFAULT 3 CHECK(max_claims>0),
 error_code text, completed_at timestamptz,
 created_at timestamptz NOT NULL DEFAULT now(),
 CHECK(decision_deadline_at = accepted_at + interval '15 seconds'),
 CHECK((status='RUNNING') = (lease_until IS NOT NULL)),
 CHECK((status='ERROR') = (error_code IS NOT NULL)),
 CHECK((status='DONE') = (completed_at IS NOT NULL)),
 CHECK(ack ?& ARRAY['turn_number','job_id','phase']),
 CHECK(ack->'turn_number'=to_jsonb(turn_number)),
 CHECK(coalesce(ack->>'job_id'=id::text AND ack->>'phase'='RESOLVING', false)),
 UNIQUE(game_id,turn_number), UNIQUE(game_id,idempotency_key)
);
CREATE UNIQUE INDEX one_job_active ON turn_jobs(game_id) WHERE status IN ('PENDING','RUNNING','ERROR');
CREATE INDEX pending_jobs ON turn_jobs(status,lease_until);
CREATE TABLE llm_attempts (
 id uuid PRIMARY KEY,
 job_id uuid NOT NULL REFERENCES turn_jobs(id) ON DELETE CASCADE,
 role_id text NOT NULL CHECK(role_id IN ('victor','lena','adrian','emma')),
 fence bigint NOT NULL CHECK(fence>0),
 status text NOT NULL CHECK(status IN ('RESERVED','SENT','SUCCEEDED','FAILED','TIMED_OUT','UNKNOWN')),
 provider text NOT NULL, model text NOT NULL, prompt_version text NOT NULL,
 projection_version integer NOT NULL CHECK(projection_version>0),
 tariff_version text NOT NULL, currency text NOT NULL CHECK(currency ~ '^[A-Z]{3}$'),
 reserved_cost numeric(18,8) NOT NULL CHECK(reserved_cost>=0),
 reserved_tokens integer NOT NULL CHECK(reserved_tokens>=0),
 capacity_released_at timestamptz,
 actual_cost numeric(18,8) CHECK(actual_cost>=0),
 input_tokens integer CHECK(input_tokens>=0), output_tokens integer CHECK(output_tokens>=0),
 provider_request_id text,
 provisional_plan jsonb CHECK(jsonb_typeof(provisional_plan)='object'),
 reserved_at timestamptz NOT NULL DEFAULT now(), sent_at timestamptz, finished_at timestamptz,
 error_code text,
 UNIQUE(job_id,role_id)
);
CREATE TABLE turn_decisions (
 job_id uuid NOT NULL REFERENCES turn_jobs(id) ON DELETE CASCADE,
 role_id text NOT NULL CHECK(role_id IN ('victor','lena','adrian','emma')),
 retained_plan jsonb NOT NULL CHECK(jsonb_typeof(retained_plan)='object'),
 source text NOT NULL CHECK(source IN ('PLAYER','LLM','MOCK','FALLBACK')),
 metadata jsonb NOT NULL DEFAULT '{}' CHECK(jsonb_typeof(metadata)='object'),
 PRIMARY KEY(job_id,role_id)
);
CREATE TABLE events (
 game_id uuid NOT NULL REFERENCES games(id) ON DELETE CASCADE,
 seq bigint NOT NULL CHECK(seq>0), turn_number int NOT NULL CHECK(turn_number>0),
 state_version bigint NOT NULL CHECK(state_version>0),
 type text NOT NULL, payload jsonb NOT NULL CHECK(jsonb_typeof(payload)='object'), audience text[] NOT NULL,
 CHECK(cardinality(audience)>0 AND audience <@ ARRAY['victor','lena','adrian','emma']::text[]),
 PRIMARY KEY(game_id,seq)
);
CREATE TABLE public_events (
 game_id uuid NOT NULL REFERENCES games(id) ON DELETE CASCADE,
 seq bigint NOT NULL CHECK(seq>0), turn_number int NOT NULL CHECK(turn_number>0),
 state_version bigint NOT NULL CHECK(state_version>0),
 type text NOT NULL, payload jsonb NOT NULL CHECK(jsonb_typeof(payload)='object'), PRIMARY KEY(game_id,seq)
);
CREATE TABLE memory_summaries (
 game_id uuid NOT NULL REFERENCES games(id) ON DELETE CASCADE,
 role_id text NOT NULL CHECK(role_id IN ('victor','lena','adrian','emma')),
 through_seq bigint NOT NULL CHECK(through_seq>=0),
 summary text NOT NULL, format_version integer NOT NULL CHECK(format_version>0),
 PRIMARY KEY(game_id,role_id,through_seq)
);
CREATE TABLE snapshots (
 game_id uuid NOT NULL REFERENCES games(id) ON DELETE CASCADE,
 version bigint NOT NULL CHECK(version>=0),
 content_version text NOT NULL, engine_version text NOT NULL,
 snapshot jsonb NOT NULL, PRIMARY KEY(game_id,version),
 CHECK(jsonb_typeof(snapshot)='object'),
 CHECK(snapshot ?& ARRAY['snapshot_schema_version','state_version','engine_version','content_version']),
 CHECK(snapshot->'snapshot_schema_version'='1'::jsonb),
 CHECK(snapshot->'state_version'=to_jsonb(version)),
 CHECK(coalesce(snapshot->>'engine_version'=engine_version AND snapshot->>'content_version'=content_version, false))
);
