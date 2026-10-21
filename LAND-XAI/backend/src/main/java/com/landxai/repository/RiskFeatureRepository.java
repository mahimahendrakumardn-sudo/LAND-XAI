package com.landxai.repository;
import com.landxai.model.RiskFeature;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;
public interface RiskFeatureRepository extends JpaRepository<RiskFeature, Long> {
    List<RiskFeature> findByRiskPredictionId(Long riskPredictionId);
}
