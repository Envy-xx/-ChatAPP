package com.chatapp.config;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

@Data
@Component
@ConfigurationProperties(prefix = "app.qiniu")
public class QiniuProperties {

    private Boolean enabled = true;

    private String accessKey;

    private String secretKey;

    private String bucket;

    private String domain;

    private Boolean privateBucket = true;

    private Long downloadExpireSeconds = 604800L;
}
