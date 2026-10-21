package com.landxai.repository;
import com.landxai.model.TransformationMemory;
import org.springframework.data.jpa.repository.JpaRepository;
import java.time.LocalDate;
import java.util.List;
public interface TransformationMemoryRepository extends JpaRepository<TransformationMemory, Long> {
    List<TransformationMemory> findByLocationId(String locationId);
    List<TransformationMemory> findByStudyAreaIdAndObservationDateBetween(Long studyAreaId, LocalDate start, LocalDate end);
}
