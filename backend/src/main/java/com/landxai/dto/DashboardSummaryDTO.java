package com.landxai.dto;
import lombok.Data;
import java.util.List;
import java.util.Map;
@Data
public class DashboardSummaryDTO {
    private Long totalStudyAreas;
    private Long totalObservations;
    private Long totalChangeEvents;
    private Long totalAlerts;
    private Long activeAlerts;
    private List<ChangeEventDTO> recentEvents;
    private Map<String, Double> lulcDistribution;
    private Map<String, Long> riskDistribution;
}
