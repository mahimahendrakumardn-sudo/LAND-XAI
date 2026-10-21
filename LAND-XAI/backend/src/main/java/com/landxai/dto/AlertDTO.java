package com.landxai.dto;

import lombok.Data;
import java.time.OffsetDateTime;

@Data
public class AlertDTO {
    private Long id;
    private String alertType;
    private String severity;
    private String title;
    private String description;
    private String message;
    private String locationName;
    private Double latitude;
    private Double longitude;
    private Double affectedArea;
    private String observationStart;
    private String observationEnd;
    private Double confidence;
    private String status;
    private String notificationStatus;
    private String recipientName;
    private Double distanceKm;
    private String studyAreaName;
    private OffsetDateTime createdAt;
}
