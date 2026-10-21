package com.landxai.repository;
import com.landxai.model.RiskPrediction;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;
public interface RiskPredictionRepository extends JpaRepository<RiskPrediction, Long> {
    List<RiskPrediction> findByStudyAreaId(Long studyAreaId);
    List<RiskPrediction> findByRiskLevel(String riskLevel);
}
