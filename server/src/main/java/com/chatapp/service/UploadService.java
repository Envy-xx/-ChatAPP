package com.chatapp.service;

import com.chatapp.dto.UploadResponse;
import org.springframework.web.multipart.MultipartFile;

public interface UploadService {

    UploadResponse uploadImage(MultipartFile file);

    UploadResponse uploadFile(MultipartFile file, String fileType);
}
