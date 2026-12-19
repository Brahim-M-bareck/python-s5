-- DDL boundary assertions only, not engine or transaction/concurrency tests.
-- Run after schema.sql in an isolated empty PostgreSQL database.
\set ON_ERROR_STOP on
BEGIN;
-- Minimal JSONB for SQL constraints: intentionally not a full domain snapshot.
INSERT INTO games (id, player_role, phase, engine_version, content_version, snapshot)
VALUES ('00000000-0000-4000-8000-000000000001', 'victor', 'RESOLVING', 'candidate-1.1', 'candidate-1.1',
'{"snapshot_schema_version":1,"game_id":"00000000-0000-4000-8000-000000000001","state_version":0,"engine_version":"candidate-1.1","content_version":"candidate-1.1"}');
INSERT INTO turn_jobs (id,game_id,turn_number,expected_version,idempotency_key,payload_hash,player_plan,ack,accepted_at,decision_deadline_at,status)
VALUES ('00000000-0000-4000-8000-000000000002','00000000-0000-4000-8000-000000000001',1,0,
'00000000-0000-4000-8000-000000000003',decode(repeat('00',32),'hex'),'{"movement":null,"action":{"type":"WAIT"}}',
'{"turn_number":1,"job_id":"00000000-0000-4000-8000-000000000002","phase":"RESOLVING"}',now(),now()+interval '15 seconds','PENDING');
DO $$
BEGIN
 BEGIN
  UPDATE games SET snapshot=snapshot-'snapshot_schema_version';
  RAISE EXCEPTION 'missing snapshot format accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 BEGIN
  UPDATE games SET snapshot=jsonb_set(snapshot,'{engine_version}','null');
  RAISE EXCEPTION 'null engine version accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 BEGIN
  UPDATE games SET snapshot=jsonb_set(snapshot,'{state_version}','2');
  RAISE EXCEPTION 'mismatched snapshot version accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 BEGIN
  UPDATE turn_jobs SET decision_deadline_at=accepted_at+interval '30 seconds';
  RAISE EXCEPTION 'extended decision deadline accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 BEGIN
  UPDATE turn_jobs SET status='RUNNING';
  RAISE EXCEPTION 'RUNNING without lease accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 UPDATE turn_jobs SET status='ERROR',error_code='HANDLER_ERROR';
 BEGIN
  INSERT INTO turn_jobs (id,game_id,turn_number,expected_version,idempotency_key,payload_hash,player_plan,ack,accepted_at,decision_deadline_at,status)
  SELECT '00000000-0000-4000-8000-000000000004',game_id,2,0,
   '00000000-0000-4000-8000-000000000005',payload_hash,player_plan,
   '{"turn_number":2,"job_id":"00000000-0000-4000-8000-000000000004","phase":"RESOLVING"}',accepted_at,decision_deadline_at,'PENDING'
  FROM turn_jobs;
  RAISE EXCEPTION 'second active job allowed while ERROR';
 EXCEPTION WHEN unique_violation THEN NULL; END;
 BEGIN
  INSERT INTO events(game_id,seq,turn_number,state_version,type,payload,audience)
  VALUES ('00000000-0000-4000-8000-000000000001',1,1,1,'MESSAGE','{}',ARRAY['unknown']);
  RAISE EXCEPTION 'unknown audience accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 INSERT INTO llm_attempts(id,job_id,role_id,fence,status,provider,model,prompt_version,projection_version,tariff_version,currency,reserved_cost,reserved_tokens)
 VALUES ('00000000-0000-4000-8000-000000000006','00000000-0000-4000-8000-000000000002','lena',1,'UNKNOWN','fixture','fixture','1',1,'fixture','USD',0.1,3000);
 BEGIN
  INSERT INTO llm_attempts(id,job_id,role_id,fence,status,provider,model,prompt_version,projection_version,tariff_version,currency,reserved_cost,reserved_tokens)
  SELECT '00000000-0000-4000-8000-000000000007',job_id,role_id,2,status,provider,model,prompt_version,projection_version,tariff_version,currency,reserved_cost,reserved_tokens FROM llm_attempts;
  RAISE EXCEPTION 'second automatic attempt accepted';
 EXCEPTION WHEN unique_violation THEN NULL; END;
 RAISE NOTICE 'OK: 8 negative SQL boundary assertions; fixtures will roll back.';
END $$;
ROLLBACK;
