package com.argus.rag.auth.mapper;
import org.apache.ibatis.annotations.*;
import java.time.LocalDateTime;
import java.util.List;
@Mapper
public interface DemoGuestMapper {
 record Session(long userId,LocalDateTime pendingDeleteAt) {}
 Session lockByHash(@Param("hash") String hash);
 @Insert("INSERT INTO demo_guest_sessions(user_id,resume_hash) VALUES(#{id},#{hash}) ON CONFLICT(user_id) DO UPDATE SET resume_hash=EXCLUDED.resume_hash,pending_delete_at=NULL") int store(@Param("id") long id,@Param("hash") String hash);
 @Update("UPDATE demo_guest_sessions SET pending_delete_at=#{until} WHERE user_id=#{id} AND pending_delete_at IS NULL") int logout(@Param("id") long id,@Param("until") LocalDateTime until);
 @Update("UPDATE demo_guest_sessions SET pending_delete_at=NULL WHERE user_id=#{id}") int restore(long id);
 List<Long> expired(@Param("now") LocalDateTime now);
 @Select("SELECT cleanup_demo_guest(#{id})") boolean deleteGuest(long id);
}
