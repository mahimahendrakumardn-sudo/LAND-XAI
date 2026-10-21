package com.landxai.dto;
import lombok.Data;
import java.util.List;
@Data
public class RiskPredictionDTO {
    private Long id;
    private String currentClass;
    private Double riskScore;
    private String riskLevel;
    private List<FeatureItem> topFeatures;
    
    @Data
    public static class FeatureItem {
        private String featureName;
        private Double shapValue;
    }
}
