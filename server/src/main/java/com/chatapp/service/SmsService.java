package com.chatapp.service;

public interface SmsService {

    void sendCode(String phone, String scene);

    void sendCode(String phone, String scene, String templateScene);

    void verifyAndConsume(String phone, String scene, String code);

    boolean wasVerifiedRecently(String phone, String scene, int minutes);
}
