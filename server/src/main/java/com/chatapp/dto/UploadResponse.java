package com.chatapp.dto;

import lombok.AllArgsConstructor;
import lombok.Data;

@Data
@AllArgsConstructor
public class UploadResponse {

    private String key;

    private String url;

    private String originalFilename;

    private String contentType;

    private Long size;
}
