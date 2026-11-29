package com.argus.rag.auth.controller;

import com.argus.rag.auth.CurrentUserService;
import com.argus.rag.auth.config.AuthProperties;
import com.argus.rag.auth.model.dto.LoginRequest;
import com.argus.rag.auth.model.vo.AuthTokensResponse;
import com.argus.rag.auth.model.vo.CurrentUserProfileResponse;
import com.argus.rag.auth.security.AuthCookieSupport;
import com.argus.rag.auth.service.AuthService;
import com.argus.rag.auth.service.AuthService.AuthTokens;
import com.argus.rag.common.api.ApiResponse;
import com.argus.rag.common.log.OperationLog;
import jakarta.servlet.http.Cookie;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * 认证控制器，提供登录、刷新令牌、登出、获取当前用户等接口。
 * <p>
 * 刷新令牌通过 httpOnly Cookie 下发，前端无需手动处理。
 */
@RestController
@RequestMapping("/api/auth")

public class AuthController {

    private final AuthService authService;
    private final AuthCookieSupport authCookieSupport;
    private final CurrentUserService currentUserService;
    private final AuthProperties authProperties;

    public AuthController(
            AuthService authService,
            AuthCookieSupport authCookieSupport,
            CurrentUserService currentUserService,
            AuthProperties authProperties
    ) {
        this.authService = authService;
        this.authCookieSupport = authCookieSupport;
        this.currentUserService = currentUserService;
        this.authProperties = authProperties;
    }

    /** 登录：返回 access token，同时通过 Cookie 下发 refresh token */
    @PostMapping("/login")
    @OperationLog
    public ApiResponse<AuthTokensResponse> login(
            @Valid @RequestBody LoginRequest request,
            HttpServletResponse response
    ) {
        AuthTokens tokens = authService.login(request.loginId(), request.password());
        authCookieSupport.writeRefreshTokenCookie(response, tokens.refreshToken());
        return ApiResponse.success(AuthTokensResponse.from(tokens));
    }

    private final java.util.concurrent.atomic.AtomicInteger guestCount = new java.util.concurrent.atomic.AtomicInteger();
    private volatile long guestWindow = System.currentTimeMillis();
    @org.springframework.beans.factory.annotation.Value("${argus.rag.auth.demo-guest-enabled:false}")
    private boolean demoGuestEnabled;

    public record GuestRequest(@jakarta.validation.constraints.Size(max=128) String previousResumeToken){@Override public String toString(){return "GuestRequest[redacted]";}}
    public record ResumeRequest(@jakarta.validation.constraints.NotBlank @jakarta.validation.constraints.Size(max=128) String resumeToken){@Override public String toString(){return "ResumeRequest[redacted]";}}
    public ApiResponse<AuthTokensResponse> guest(HttpServletResponse response){return guest(null,response);}
    @PostMapping("/demo-guest")
    public synchronized ApiResponse<AuthTokensResponse> guest(@Valid @RequestBody(required=false) GuestRequest request,HttpServletResponse response) {
        if (!demoGuestEnabled) throw new com.argus.rag.common.exception.BusinessException("体验入口暂未开启");
        long now = System.currentTimeMillis();
        if (now - guestWindow >= 60000) {
            guestWindow = now;
            guestCount.set(0);
        }
        if (guestCount.incrementAndGet() > 30)
            throw new com.argus.rag.common.exception.BusinessException("体验人数较多，请稍后再试");
        AuthTokens tokens = authService.createDemoGuest(request==null?null:request.previousResumeToken());
        authCookieSupport.writeRefreshTokenCookie(response, tokens.refreshToken());
        return ApiResponse.success(AuthTokensResponse.from(tokens));
    }

    @PostMapping("/demo-guest/resume")
    public ApiResponse<AuthTokensResponse> resume(@Valid @RequestBody ResumeRequest request,HttpServletResponse response){if(!demoGuestEnabled)throw new com.argus.rag.common.exception.BusinessException("体验入口暂未开启");var tokens=authService.resumeDemoGuest(request.resumeToken());authCookieSupport.writeRefreshTokenCookie(response,tokens.refreshToken());return ApiResponse.success(AuthTokensResponse.from(tokens));}

    /** 刷新令牌：从 Cookie 读取 refresh token，返回新的 access token 和 refresh token */
    @PostMapping("/refresh")
    public ApiResponse<AuthTokensResponse> refresh(
            HttpServletRequest request,
            HttpServletResponse response
    ) {
        String refreshToken = extractRefreshToken(request);
        AuthTokens tokens = authService.refresh(refreshToken);
        authCookieSupport.writeRefreshTokenCookie(response, tokens.refreshToken());
        return ApiResponse.success(AuthTokensResponse.from(tokens));
    }

    /** 登出：吊销 refresh token 并清除 Cookie */
    @PostMapping("/logout")
    public ApiResponse<Void> logout( HttpServletRequest request,HttpServletResponse response) {
        authService.logout(extractRefreshToken(request));
        authCookieSupport.clearRefreshTokenCookie(response);
        return ApiResponse.success(null);
    }

    /** 获取当前登录用户信息 */
    @GetMapping("/me")
    public ApiResponse<CurrentUserProfileResponse> currentUser() {
        return ApiResponse.success(CurrentUserProfileResponse.from(currentUserService.getRequiredCurrentUser()));
    }

    private String extractRefreshToken(HttpServletRequest request) {
        Cookie[] cookies = request.getCookies();
        if (cookies == null || cookies.length == 0) {
            return null;
        }
        String refreshCookieName = authProperties.getRefreshCookieName();
        for (Cookie cookie : cookies) {
            if (refreshCookieName.equals(cookie.getName())) {
                return cookie.getValue();
            }
        }
        return null;
    }
}
