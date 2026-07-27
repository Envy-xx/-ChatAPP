package com.chatapp.service;

import com.chatapp.dto.LoginRequest;
import com.chatapp.dto.LoginResponse;
import com.chatapp.dto.PhoneLoginRequest;
import com.chatapp.dto.RegisterRequest;
import com.chatapp.dto.ResetPasswordRequest;

public interface AuthService {

    void register(RegisterRequest request);

    LoginResponse login(LoginRequest request);

    LoginResponse phoneLogin(PhoneLoginRequest request);

    void resetPassword(ResetPasswordRequest request);
}
