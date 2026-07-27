package com.chatapp.service.impl;

import com.aliyun.dypnsapi20170525.Client;
import com.aliyun.dypnsapi20170525.models.CheckSmsVerifyCodeRequest;
import com.aliyun.dypnsapi20170525.models.CheckSmsVerifyCodeResponse;
import com.aliyun.dypnsapi20170525.models.CheckSmsVerifyCodeResponseBody;
import com.aliyun.dypnsapi20170525.models.SendSmsVerifyCodeRequest;
import com.aliyun.dypnsapi20170525.models.SendSmsVerifyCodeResponse;
import com.aliyun.dypnsapi20170525.models.SendSmsVerifyCodeResponseBody;
import com.aliyun.teaopenapi.models.Config;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.chatapp.common.BusinessException;
import com.chatapp.config.SmsProperties;
import com.chatapp.entity.SmsCode;
import com.chatapp.mapper.SmsCodeMapper;
import com.chatapp.service.SmsService;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.util.Set;

@Service
public class SmsServiceImpl implements SmsService {

    private static final Set<String> SCENES = Set.of("register", "login", "bind", "reset");
    private static final SecureRandom RANDOM = new SecureRandom();
    private static final String REMOTE_CODE_PLACEHOLDER = "__REMOTE__";

    private final SmsCodeMapper smsCodeMapper;
    private final SmsProperties smsProperties;

    public SmsServiceImpl(SmsCodeMapper smsCodeMapper, SmsProperties smsProperties) {
        this.smsCodeMapper = smsCodeMapper;
        this.smsProperties = smsProperties;
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void sendCode(String phone, String scene) {
        sendCode(phone, scene, scene);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void sendCode(String phone, String scene, String templateScene) {
        validateScene(scene);
        LocalDateTime now = LocalDateTime.now();
        SmsCode latest = findLatest(phone, scene);
        if (latest != null && latest.getSentAt() != null
                && latest.getSentAt().isAfter(now.minusSeconds(resendIntervalSeconds()))) {
            throw new BusinessException("验证码已发送，请稍后再试");
        }

        String code = Boolean.TRUE.equals(smsProperties.getEnabled())
                ? REMOTE_CODE_PLACEHOLDER
                : String.format("%06d", RANDOM.nextInt(1_000_000));
        sendAliyunSms(phone, code, templateCode(templateScene));

        SmsCode smsCode = new SmsCode();
        smsCode.setPhone(phone);
        smsCode.setScene(scene);
        smsCode.setCode(code);
        smsCode.setUsed(false);
        smsCode.setSentAt(now);
        smsCode.setExpiresAt(now.plusMinutes(expireMinutes()));
        smsCode.setCreatedAt(now);
        smsCodeMapper.insert(smsCode);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void verifyAndConsume(String phone, String scene, String code) {
        validateScene(scene);
        SmsCode smsCode = findLatestUnused(phone, scene);
        if (smsCode == null || smsCode.getExpiresAt() == null || smsCode.getExpiresAt().isBefore(LocalDateTime.now())) {
            throw new BusinessException("验证码错误或已过期");
        }

        if (REMOTE_CODE_PLACEHOLDER.equals(smsCode.getCode())) {
            checkAliyunSmsCode(phone, code);
        } else if (!smsCode.getCode().equals(code)) {
            throw new BusinessException("验证码错误或已过期");
        }

        smsCode.setUsed(true);
        smsCode.setVerifiedAt(LocalDateTime.now());
        smsCodeMapper.updateById(smsCode);
    }

    @Override
    public boolean wasVerifiedRecently(String phone, String scene, int minutes) {
        validateScene(scene);
        SmsCode smsCode = smsCodeMapper.selectOne(new LambdaQueryWrapper<SmsCode>()
                .eq(SmsCode::getPhone, phone)
                .eq(SmsCode::getScene, scene)
                .eq(SmsCode::getUsed, true)
                .orderByDesc(SmsCode::getVerifiedAt)
                .last("LIMIT 1"));
        return smsCode != null && smsCode.getVerifiedAt() != null
                && smsCode.getVerifiedAt().isAfter(LocalDateTime.now().minusMinutes(minutes));
    }

    private SmsCode findLatest(String phone, String scene) {
        return smsCodeMapper.selectOne(new LambdaQueryWrapper<SmsCode>()
                .eq(SmsCode::getPhone, phone)
                .eq(SmsCode::getScene, scene)
                .orderByDesc(SmsCode::getSentAt)
                .last("LIMIT 1"));
    }

    private SmsCode findLatestUnused(String phone, String scene) {
        return smsCodeMapper.selectOne(new LambdaQueryWrapper<SmsCode>()
                .eq(SmsCode::getPhone, phone)
                .eq(SmsCode::getScene, scene)
                .eq(SmsCode::getUsed, false)
                .orderByDesc(SmsCode::getSentAt)
                .last("LIMIT 1"));
    }

    private void sendAliyunSms(String phone, String code, String templateCode) {
        if (!Boolean.TRUE.equals(smsProperties.getEnabled())) {
            System.out.println("短信验证码：" + phone + " -> " + code);
            return;
        }
        validateAliyunConfig();
        try {
            SendSmsVerifyCodeRequest request = new SendSmsVerifyCodeRequest()
                    .setPhoneNumber(phone)
                    .setCountryCode("86")
                    .setSignName(smsProperties.getSignName())
                    .setTemplateCode(templateCode)
                    .setTemplateParam("{\"code\":\"##code##\",\"min\":\"" + expireMinutes() + "\"}")
                    .setCodeType(1L)
                    .setCodeLength(6L)
                    .setValidTime(expireMinutes() * 60L)
                    .setInterval((long) resendIntervalSeconds())
                    .setDuplicatePolicy(1L)
                    .setReturnVerifyCode(false);
            SendSmsVerifyCodeResponse response = createAliyunClient().sendSmsVerifyCode(request);
            SendSmsVerifyCodeResponseBody body = response == null ? null : response.getBody();
            if (body == null || !Boolean.TRUE.equals(body.getSuccess()) || !"OK".equals(body.getCode())) {
                throw new BusinessException(body == null ? "短信验证码发送失败" : body.getMessage());
            }
        } catch (BusinessException exception) {
            throw exception;
        } catch (Exception exception) {
            throw new BusinessException("短信验证码发送失败：" + exception.getMessage());
        }
    }

    private void checkAliyunSmsCode(String phone, String code) {
        validateAliyunConfig();
        try {
            CheckSmsVerifyCodeRequest request = new CheckSmsVerifyCodeRequest()
                    .setPhoneNumber(phone)
                    .setCountryCode("86")
                    .setVerifyCode(code);
            CheckSmsVerifyCodeResponse response = createAliyunClient().checkSmsVerifyCode(request);
            CheckSmsVerifyCodeResponseBody body = response == null ? null : response.getBody();
            String verifyResult = body == null || body.getModel() == null ? null : body.getModel().getVerifyResult();
            if (body == null || !Boolean.TRUE.equals(body.getSuccess())
                    || !"OK".equals(body.getCode()) || !"PASS".equals(verifyResult)) {
                throw new BusinessException("验证码错误或已过期");
            }
        } catch (BusinessException exception) {
            throw exception;
        } catch (Exception exception) {
            throw new BusinessException("验证码校验失败：" + exception.getMessage());
        }
    }

    private Client createAliyunClient() throws Exception {
        Config config = new Config()
                .setAccessKeyId(smsProperties.getAccessKeyId())
                .setAccessKeySecret(smsProperties.getAccessKeySecret());
        config.endpoint = "dypnsapi.aliyuncs.com";
        return new Client(config);
    }

    private void validateAliyunConfig() {
        if (isBlank(smsProperties.getAccessKeyId()) || isBlank(smsProperties.getAccessKeySecret())
                || isBlank(smsProperties.getSignName())) {
            throw new BusinessException("请先配置阿里云号码认证短信认证的 AccessKey、短信签名和模板 Code");
        }
    }

    private void validateScene(String scene) {
        if (!SCENES.contains(scene)) {
            throw new BusinessException("验证码场景不正确");
        }
    }

    private long expireMinutes() {
        Integer value = smsProperties.getExpireMinutes();
        return value == null || value <= 0 ? 5L : value.longValue();
    }

    private int resendIntervalSeconds() {
        Integer value = smsProperties.getResendIntervalSeconds();
        return value == null || value <= 0 ? 60 : value;
    }

    private String templateCode(String templateScene) {
        String code;
        if ("reset".equals(templateScene)) {
            code = smsProperties.getResetPasswordTemplateCode();
        } else if ("changePhone".equals(templateScene)) {
            code = smsProperties.getChangePhoneTemplateCode();
        } else if ("bindNewPhone".equals(templateScene)) {
            code = smsProperties.getBindNewPhoneTemplateCode();
        } else if ("verifyBindPhone".equals(templateScene)) {
            code = smsProperties.getVerifyBindPhoneTemplateCode();
        } else {
            code = smsProperties.getRegisterLoginTemplateCode();
        }
        if (isBlank(code)) {
            code = smsProperties.getTemplateCode();
        }
        if (isBlank(code)) {
            throw new BusinessException("请先配置阿里云号码认证短信认证模板 Code");
        }
        if (code.startsWith("SMS_")) {
            throw new BusinessException("当前应配置号码认证短信认证模板 Code，例如 100001，不是普通短信服务 SMS_ 模板");
        }
        return code;
    }

    private boolean isBlank(String value) {
        return value == null || value.trim().isEmpty();
    }
}
