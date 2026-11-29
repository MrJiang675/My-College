-- Apply after schema.sql and college.sql. No broad FK rewrite; only registered demo tenants can be deleted.
CREATE TABLE IF NOT EXISTS demo_guest_sessions (
 user_id BIGINT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
 resume_hash VARCHAR(64) NOT NULL UNIQUE,
 pending_delete_at TIMESTAMP NULL,
 created_at TIMESTAMP NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS demo_guest_expiry_idx ON demo_guest_sessions(pending_delete_at) WHERE pending_delete_at IS NOT NULL;
CREATE OR REPLACE FUNCTION cleanup_demo_guest(guest_id BIGINT) RETURNS BOOLEAN LANGUAGE plpgsql AS $$
DECLARE g RECORD; successor BIGINT; private_groups BIGINT[]; guest_docs BIGINT[];
BEGIN
 PERFORM 1 FROM users u JOIN demo_guest_sessions d ON d.user_id=u.id
  WHERE u.id=guest_id AND u.username ~ '^demo_guest_[a-f0-9]{32}$' AND u.system_role='USER' FOR UPDATE OF u,d;
 IF NOT FOUND THEN RETURN false; END IF;
 -- Preserve shared groups and other users' data. Existing members (or remaining real-data owners) inherit ownership.
 FOR g IN SELECT id FROM groups WHERE owner_user_id=guest_id ORDER BY id FOR UPDATE LOOP
  SELECT min(candidate) INTO successor FROM (
   SELECT user_id AS candidate FROM group_memberships WHERE group_id=g.id AND user_id<>guest_id
   UNION SELECT uploader_user_id FROM documents WHERE group_id=g.id AND uploader_user_id<>guest_id
   UNION SELECT uploader_user_id FROM document_upload_sessions WHERE group_id=g.id AND uploader_user_id<>guest_id
   UNION SELECT user_id FROM qa_records WHERE group_id=g.id AND user_id<>guest_id
  ) retained;
  IF successor IS NOT NULL THEN
   UPDATE groups SET owner_user_id=successor WHERE id=g.id;
   INSERT INTO group_memberships(group_id,user_id,role) VALUES(g.id,successor,'OWNER')
    ON CONFLICT(group_id,user_id) DO UPDATE SET role='OWNER';
  END IF;
 END LOOP;
 SELECT coalesce(array_agg(id),ARRAY[]::BIGINT[]) INTO private_groups FROM groups WHERE owner_user_id=guest_id;
 SELECT coalesce(array_agg(id),ARRAY[]::BIGINT[]) INTO guest_docs FROM documents WHERE uploader_user_id=guest_id OR group_id=ANY(private_groups);
 DELETE FROM qa_record_citations WHERE qa_record_id IN(SELECT id FROM qa_records WHERE user_id=guest_id OR group_id=ANY(private_groups)) OR document_id=ANY(guest_docs);
 DELETE FROM qa_records WHERE user_id=guest_id OR group_id=ANY(private_groups);
 DELETE FROM assistant_messages WHERE session_id IN(SELECT id FROM assistant_sessions WHERE user_id=guest_id);
 DELETE FROM assistant_session_contexts WHERE session_id IN(SELECT id FROM assistant_sessions WHERE user_id=guest_id);
 DELETE FROM assistant_sessions WHERE user_id=guest_id;
 DELETE FROM document_upload_chunks WHERE upload_id IN(SELECT upload_id FROM document_upload_sessions WHERE uploader_user_id=guest_id OR group_id=ANY(private_groups));
 DELETE FROM document_upload_sessions WHERE uploader_user_id=guest_id OR group_id=ANY(private_groups);
 DELETE FROM ingestion_jobs WHERE document_id=ANY(guest_docs) OR group_id=ANY(private_groups);
 DELETE FROM document_chunks WHERE document_id=ANY(guest_docs) OR group_id=ANY(private_groups);
 DELETE FROM vector_store WHERE metadata->>'documentId' IN(SELECT unnest(guest_docs)::TEXT) OR metadata->>'document_id' IN(SELECT unnest(guest_docs)::TEXT);
 DELETE FROM documents WHERE id=ANY(guest_docs);
 DELETE FROM group_invitations WHERE inviter_user_id=guest_id OR invitee_user_id=guest_id OR group_id=ANY(private_groups);
 DELETE FROM group_join_requests WHERE applicant_user_id=guest_id OR group_id=ANY(private_groups);
 UPDATE group_join_requests SET decided_by_user_id=NULL WHERE decided_by_user_id=guest_id;
 DELETE FROM group_memberships WHERE user_id=guest_id OR group_id=ANY(private_groups);
 DELETE FROM groups WHERE id=ANY(private_groups);
 DELETE FROM llm_usage_records WHERE user_id=guest_id OR group_id=ANY(private_groups);
 DELETE FROM user_refresh_tokens WHERE user_id=guest_id;
 DELETE FROM college_workspace WHERE owner_id=guest_id;
 DELETE FROM users WHERE id=guest_id;
 RETURN true;
END $$;
