package com.argus.rag.auth.service;
import com.argus.rag.auth.mapper.DemoGuestMapper;
import com.argus.rag.common.exception.BusinessException;
import org.junit.jupiter.api.Test;
import org.springframework.test.util.ReflectionTestUtils;
import java.time.*;
import java.util.List;
import static org.mockito.Mockito.*;
import static org.junit.jupiter.api.Assertions.*;
class DemoGuestLifecycleTest {
 final DemoGuestMapper mapper=mock(DemoGuestMapper.class);
 final Clock clock=Clock.fixed(Instant.parse("2026-11-29T00:00:00Z"),ZoneOffset.UTC);
 final DemoGuestLifecycle service=new DemoGuestLifecycle(mapper,clock);
 final String token="a".repeat(43);
 @Test void storesOnlyDigestAndGeneratesIndependentSecrets(){String a=service.issue(7),b=service.issue(7);assertEquals(43,a.length());assertNotEquals(a,b);verify(mapper).store(7,DemoGuestLifecycle.hash(a));assertFalse(DemoGuestLifecycle.hash(a).contains(a));}
 @Test void logoutUsesExactlyTwoMinutes(){service.logout(7);verify(mapper).logout(7,LocalDateTime.now(clock).plusSeconds(120));}
 @Test void resumeRequiresPendingUnexpiredSession(){for(LocalDateTime deadline:new LocalDateTime[]{null,LocalDateTime.now(clock),LocalDateTime.now(clock).minusSeconds(1)}){when(mapper.lockByHash(DemoGuestLifecycle.hash(token))).thenReturn(new DemoGuestMapper.Session(7,deadline));assertThrows(BusinessException.class,()->service.claim(token));}verify(mapper,never()).restore(anyLong());}
 @Test void validResumeRestoresSameOwner(){when(mapper.lockByHash(DemoGuestLifecycle.hash(token))).thenReturn(new DemoGuestMapper.Session(7,LocalDateTime.now(clock).plusSeconds(1)));assertEquals(7,service.claim(token));verify(mapper).restore(7);}
 @Test void replacementDeletesOnlyMatchingRegisteredOwner(){service.replace(null);service.replace("invalid");service.replace(token);verify(mapper,never()).deleteGuest(anyLong());when(mapper.lockByHash(DemoGuestLifecycle.hash(token))).thenReturn(new DemoGuestMapper.Session(9,null));service.replace(token);verify(mapper).deleteGuest(9);}
 @Test void malformedSecretCannotReachDatabase(){assertThrows(BusinessException.class,()->service.claim("invalid"));verifyNoInteractions(mapper);}
 @Test void cleanupDisabledByDefaultAndSelectsExpiredWhenEnabled(){service.purge();verifyNoInteractions(mapper);ReflectionTestUtils.setField(service,"enabled",true);when(mapper.expired(LocalDateTime.now(clock))).thenReturn(List.of(7L));service.purge();verify(mapper).deleteGuest(7);}
}
