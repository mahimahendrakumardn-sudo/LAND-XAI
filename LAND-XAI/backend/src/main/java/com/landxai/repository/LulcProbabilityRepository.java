package com.landxai.repository;
import com.landxai.model.LulcProbability;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;
public interface LulcProbabilityRepository extends JpaRepository<LulcProbability, Long> {
    List<LulcProbability> findByPredictionId(Long predictionId);
}
