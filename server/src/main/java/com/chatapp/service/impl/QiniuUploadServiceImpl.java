package com.chatapp.service.impl;

import com.chatapp.common.BusinessException;
import com.chatapp.config.QiniuProperties;
import com.chatapp.dto.UploadResponse;
import com.chatapp.service.UploadService;
import com.qiniu.common.QiniuException;
import com.qiniu.http.Response;
import com.qiniu.storage.Configuration;
import com.qiniu.storage.UploadManager;
import com.qiniu.util.Auth;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;

@Service
public class QiniuUploadServiceImpl implements UploadService {

    private final QiniuProperties properties;

    public QiniuUploadServiceImpl(QiniuProperties properties) {
        this.properties = properties;
    }

    @Override
    public UploadResponse uploadImage(MultipartFile file) {
        validateImage(file);
        return uploadToQiniu(file, "image");
    }

    @Override
    public UploadResponse uploadFile(MultipartFile file, String fileType) {
        validateFile(file);
        String normalizedType = normalizeFileType(fileType, file.getContentType());
        if ("image".equals(normalizedType)) {
            validateImage(file);
        }
        return uploadToQiniu(file, normalizedType);
    }

    private UploadResponse uploadToQiniu(MultipartFile file, String fileType) {
        validateQiniuConfig();

        String key = buildKey(file.getOriginalFilename(), fileType);
        Auth auth = Auth.create(properties.getAccessKey(), properties.getSecretKey());
        String uploadToken = auth.uploadToken(properties.getBucket());
        UploadManager uploadManager = new UploadManager(new Configuration());

        try {
            Response response = uploadManager.put(file.getBytes(), key, uploadToken);
            if (!response.isOK()) {
                throw new BusinessException("文件上传失败");
            }
            String publicUrl = normalizeDomain(properties.getDomain()) + "/" + key;
            String url = Boolean.TRUE.equals(properties.getPrivateBucket())
                    ? auth.privateDownloadUrl(publicUrl, properties.getDownloadExpireSeconds())
                    : publicUrl;
            return new UploadResponse(key, url, file.getOriginalFilename(), file.getContentType(), file.getSize());
        } catch (QiniuException exception) {
            throw new BusinessException("七牛云上传失败：" + exception.code());
        } catch (IOException exception) {
            throw new BusinessException("读取文件失败");
        }
    }

    private void validateFile(MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new BusinessException("请选择文件");
        }
    }

    private void validateImage(MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new BusinessException("请选择图片");
        }
        String contentType = file.getContentType();
        if (contentType == null || !contentType.startsWith("image/")) {
            throw new BusinessException("只能上传图片文件");
        }
    }

    private void validateQiniuConfig() {
        List<String> missing = new ArrayList<>();
        if (!Boolean.TRUE.equals(properties.getEnabled())) {
            missing.add("app.qiniu.enabled=true");
        }
        if (isBlank(properties.getAccessKey())) {
            missing.add("app.qiniu.access-key");
        }
        if (isBlank(properties.getSecretKey())) {
            missing.add("app.qiniu.secret-key");
        }
        if (isBlank(properties.getBucket())) {
            missing.add("app.qiniu.bucket");
        }
        if (isBlank(properties.getDomain())) {
            missing.add("app.qiniu.domain");
        }
        if (!missing.isEmpty()) {
            throw new BusinessException("七牛云配置不完整，缺少：" + String.join("、", missing));
        }
    }

    private String normalizeFileType(String fileType, String contentType) {
        String value = isBlank(fileType) ? "" : fileType.trim().toLowerCase(Locale.ROOT);
        if (!"image".equals(value) && !"video".equals(value) && !"file".equals(value)) {
            value = "";
        }
        if (isBlank(value) && contentType != null && contentType.startsWith("image/")) {
            return "image";
        }
        if (isBlank(value) && contentType != null && contentType.startsWith("video/")) {
            return "video";
        }
        return isBlank(value) ? "file" : value;
    }

    private String buildKey(String originalFilename, String fileType) {
        String extension = "";
        if (originalFilename != null && originalFilename.contains(".")) {
            extension = originalFilename.substring(originalFilename.lastIndexOf(".")).toLowerCase(Locale.ROOT);
        }
        LocalDate today = LocalDate.now();
        return String.format("chat/%s/%d/%02d/%02d/%s%s",
                fileType,
                today.getYear(),
                today.getMonthValue(),
                today.getDayOfMonth(),
                UUID.randomUUID(),
                extension);
    }

    private String normalizeDomain(String domain) {
        String value = domain.trim();
        while (value.endsWith("/")) {
            value = value.substring(0, value.length() - 1);
        }
        if (!value.startsWith("http://") && !value.startsWith("https://")) {
            value = "http://" + value;
        }
        return value;
    }

    private boolean isBlank(String value) {
        return value == null || value.trim().isEmpty();
    }
}
