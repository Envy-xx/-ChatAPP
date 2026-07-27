package com.chatapp.config;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

@Data
@Component
@ConfigurationProperties(prefix = "app.sms")
public class SmsProperties {

    private Boolean enabled = false;

    private String regionId = "cn-hangzhou";

    private String accessKeyId;

    private String accessKeySecret;

    private String signName;

    private String templateCode;

    private String registerLoginTemplateCode = "100001";

    private String changePhoneTemplateCode = "100002";

    private String resetPasswordTemplateCode = "100003";

    private String bindNewPhoneTemplateCode = "100004";

    private String verifyBindPhoneTemplateCode = "100005";

    private Integer expireMinutes = 5;

    private Integer resendIntervalSeconds = 60;
}
