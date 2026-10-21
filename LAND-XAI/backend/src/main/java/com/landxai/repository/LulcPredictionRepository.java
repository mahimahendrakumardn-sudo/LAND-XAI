package com.landxai.repository;
import com.landxai.model.LulcPrediction;
import org.springframework.data.jpa.repository.JpaRepository;
import java.time.LocalDate;
import java.util.List;
public interface LulcPredictionRepository extends JpaRepository<LulcPrediction, Long> {
    List<LulcPrediction> findByStudyAreaIdAndPredictionDate(Long studyAreaId, LocalDate predictionDate);
    List<LulcPrediction> findByObservationId(Long observationId);
}
