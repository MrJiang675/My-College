"""Disposable PostgreSQL relational cleanup test. DB connection from PG* env, never production.
Vector-only DDL is replaced with a plain array in this fixture; no vector search is tested.
All DDL and fixtures are rolled back. Requires psycopg2.
"""
import os,re
from pathlib import Path
import psycopg2
root=Path(__file__).resolve().parents[2]
assert os.environ.get('PGHOST') in ('127.0.0.1','localhost'), 'local test databases only'
conn=psycopg2.connect(connect_timeout=4)
try:
 with conn.cursor() as c:
  c.execute('CREATE SCHEMA experience_cleanup_check');c.execute('SET search_path TO experience_cleanup_check,public')
  schema=(root/'sql/schema.sql').read_text(encoding='utf-8')
  schema=schema.replace('CREATE EXTENSION IF NOT EXISTS vector;','').replace('VECTOR(1024)','REAL[]')
  schema=re.sub(r'CREATE INDEX IF NOT EXISTS idx_vector_embedding_hnsw.*?;', '',schema,flags=re.S)
  c.execute(schema)
  for path in ['sql/college.sql','sql/demo-guest.sql']:c.execute((root/path).read_text(encoding='utf-8'))
  c.execute("INSERT INTO users(user_code,username,email,display_name,password_hash) VALUES('demo_guest_'||repeat('a',32),'demo_guest_'||repeat('a',32),'demo@example.invalid','demo','disabled'),('real','real','real@example.invalid','real','disabled') RETURNING id")
  guest,real=[r[0] for r in c.fetchall()]
  c.execute("INSERT INTO demo_guest_sessions(user_id,resume_hash) VALUES(%s,repeat('a',64))",(guest,))
  c.execute("INSERT INTO groups(group_code,group_name,owner_user_id) VALUES('shared','shared',%s),('private','private',%s) RETURNING id",(guest,guest));shared,private=[r[0] for r in c.fetchall()]
  c.execute("INSERT INTO group_memberships(group_id,user_id,role) VALUES(%s,%s,'MEMBER')",(shared,real))
  c.execute("INSERT INTO college_workspace VALUES(%s,1,'{}'),(%s,1,'{}')",(guest,real))
  c.execute("INSERT INTO documents(group_id,uploader_user_id,file_name,file_hash) VALUES(%s,%s,'demo.pdf','demo-fixture'),(%s,%s,'real.pdf','real-fixture') RETURNING id",(shared,guest,shared,real));demo_doc,real_doc=[r[0] for r in c.fetchall()]
  for doc in [demo_doc,real_doc]:
   c.execute("INSERT INTO document_chunks(document_id,group_id,chunk_index,chunk_text) VALUES(%s,%s,0,'fixture')",(doc,shared))
   c.execute("INSERT INTO ingestion_jobs(document_id,group_id) VALUES(%s,%s)",(doc,shared))
   c.execute("INSERT INTO vector_store(id,metadata) VALUES(%s,jsonb_build_object('documentId',%s::text))",(str(doc),str(doc)))
  c.execute("INSERT INTO qa_records(user_id,group_id,question,endpoint) VALUES(%s,%s,'fixture','test'),(%s,%s,'fixture','test') RETURNING id",(guest,shared,real,shared));guest_qa,real_qa=[r[0] for r in c.fetchall()]
  c.execute("INSERT INTO qa_record_citations(qa_record_id,document_id,file_name) VALUES(%s,%s,'demo.pdf'),(%s,%s,'real.pdf')",(guest_qa,demo_doc,real_qa,real_doc))
  c.execute("INSERT INTO assistant_sessions(user_id) VALUES(%s) RETURNING id",(guest,));session=c.fetchone()[0]
  c.execute("INSERT INTO assistant_messages(session_id,role,tool_mode,content) VALUES(%s,'USER','NONE','fixture')",(session,))
  c.execute("INSERT INTO assistant_session_contexts(session_id) VALUES(%s)",(session,))
  c.execute("INSERT INTO document_upload_sessions(upload_id,group_id,uploader_user_id,file_name,expires_at) VALUES('demo-upload',%s,%s,'demo.pdf',now()+interval '1 day')",(shared,guest))
  c.execute("INSERT INTO document_upload_chunks(upload_id,chunk_index) VALUES('demo-upload',0)")
  c.execute("INSERT INTO group_invitations(group_id,inviter_user_id,invitee_user_id) VALUES(%s,%s,%s)",(shared,guest,real))
  c.execute("INSERT INTO group_join_requests(group_id,applicant_user_id,decided_by_user_id) VALUES(%s,%s,%s)",(shared,real,guest))
  c.execute("INSERT INTO llm_usage_records(user_id,module,endpoint) VALUES(%s,'LEARNING','test')",(guest,))
  c.execute("INSERT INTO user_refresh_tokens(user_id,token_id,token_hash,expires_at) VALUES(%s,'fixture-id','fixture-hash',now()+interval '1 day')",(guest,))
  c.execute('SELECT cleanup_demo_guest(%s)',(real,));assert c.fetchone()==(False,)
  c.execute('SELECT cleanup_demo_guest(%s)',(guest,));assert c.fetchone()==(True,)
  c.execute('SELECT owner_user_id FROM groups WHERE id=%s',(shared,));assert c.fetchone()==(real,)
  c.execute('SELECT count(*) FROM groups WHERE id=%s',(private,));assert c.fetchone()==(0,)
  c.execute('SELECT count(*) FROM college_workspace WHERE owner_id=%s',(real,));assert c.fetchone()==(1,)
  c.execute('SELECT count(*) FROM users WHERE id=%s',(guest,));assert c.fetchone()==(0,)
  for table in ['documents','document_chunks','ingestion_jobs','vector_store','qa_records','qa_record_citations']:
   c.execute('SELECT count(*) FROM '+table);assert c.fetchone()==(1,),table
  for table in ['assistant_messages','assistant_session_contexts','assistant_sessions','document_upload_sessions','document_upload_chunks','group_invitations','llm_usage_records','user_refresh_tokens','demo_guest_sessions']:
   c.execute('SELECT count(*) FROM '+table);assert c.fetchone()==(0,),table
  c.execute('SELECT decided_by_user_id FROM group_join_requests WHERE applicant_user_id=%s',(real,));assert c.fetchone()==(None,)
  print('PASS: registered demo removed, non-demo retained, shared group transferred, private group removed, real workspace retained; rollback')
finally:conn.rollback();conn.close()
