package com.argus.rag.auth.service;

import com.argus.rag.auth.mapper.DemoGuestMapper;
import com.argus.rag.common.exception.BusinessException;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.Clock;
import java.time.LocalDateTime;
import java.util.Base64;
import java.util.HexFormat;

/** Capability-based recovery; only registered demo tenants are eligible for deletion. */
@Service
public class DemoGuestLifecycle {
    private static final String TOKEN_PATTERN = "[A-Za-z0-9_-]{43}";
    private static final String EXPIRED = "原演示空间已过期清理，请点击开启新演示";
    private static final SecureRandom RANDOM = new SecureRandom();
    private final DemoGuestMapper mapper;
    private final Clock clock;

    @Value("${argus.rag.auth.demo-guest-enabled:false}")
    private boolean enabled;

    public DemoGuestLifecycle(DemoGuestMapper mapper, Clock clock) {
        this.mapper = mapper;
        this.clock = clock;
    }

    static String hash(String token) {
        if (token == null || !token.matches(TOKEN_PATTERN)) throw new BusinessException(EXPIRED);
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                    .digest(token.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException impossible) {
            throw new IllegalStateException(impossible);
        }
    }

    @Transactional
    public String issue(long id) {
        byte[] bytes = new byte[32];
        RANDOM.nextBytes(bytes);
        String token = Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
        mapper.store(id, hash(token));
        return token;
    }

    @Transactional
    public void replace(String previous) {
        if (previous == null || !previous.matches(TOKEN_PATTERN)) return;
        var session = mapper.lockByHash(hash(previous));
        if (session != null) mapper.deleteGuest(session.userId());
    }

    @Transactional
    public void logout(long id) {
        // Mapper only schedules once; retries must not extend the recovery window.
        mapper.logout(id, LocalDateTime.now(clock).plusSeconds(120));
    }

    @Transactional
    public long claim(String token) {
        var session = mapper.lockByHash(hash(token));
        if (session == null || session.pendingDeleteAt() == null
                || !session.pendingDeleteAt().isAfter(LocalDateTime.now(clock))) {
            throw new BusinessException(EXPIRED);
        }
        mapper.restore(session.userId());
        return session.userId();
    }

    @Scheduled(fixedDelay = 30000)
    @Transactional
    public void purge() {
        if (!enabled) return;
        for (long id : mapper.expired(LocalDateTime.now(clock))) mapper.deleteGuest(id);
    }
}
