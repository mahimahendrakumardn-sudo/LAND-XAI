package com.landxai.dto;
import lombok.Data;
@Data
public class HealthResponse {
    private String status;
    private String service;
    private String version;
    private String timestamp;
    private boolean database;
    private boolean mlService;
}
