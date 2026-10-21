package com.landxai.dto;
import lombok.Data;
import java.time.LocalDate;
@Data
public class ChangeEventDTO {
    private Long id;
    private String eventCode;
    private Long studyAreaId;
    private String studyAreaName;
    private String previousClass;
    private String currentClass;
    private String trajectory;
    private String changeType;
    private String persistenceLevel;
    private LocalDate firstDetectedDate;
    private LocalDate confirmedDate;
    private Double confidence;
    private String severity;
}
