package com.landxai.repository;
import com.landxai.model.SatelliteObservation;
import org.springframework.data.jpa.repository.JpaRepository;
import java.time.LocalDate;
import java.util.List;
public interface SatelliteObservationRepository extends JpaRepository<SatelliteObservation, Long> {
    List<SatelliteObservation> findByStudyAreaId(Long studyAreaId);
    List<SatelliteObservation> findBySourceAndAcquisitionDateBetween(String source, LocalDate start, LocalDate end);
    List<SatelliteObservation> findByProcessingStatus(String processingStatus);
}
