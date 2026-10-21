package com.landxai.dto;
import lombok.Data;
import java.time.LocalDate;
@Data
public class SatelliteObservationDTO {
    private Long id;
    private String source;
    private String sceneId;
    private LocalDate acquisitionDate;
    private Double cloudCoverPct;
    private Double qualityScore;
    private String processingStatus;
}
