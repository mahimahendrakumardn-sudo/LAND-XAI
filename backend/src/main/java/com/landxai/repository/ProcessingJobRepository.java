package com.landxai.repository;
import com.landxai.model.ProcessingJob;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;
public interface ProcessingJobRepository extends JpaRepository<ProcessingJob, Long> {
    List<ProcessingJob> findByStatus(String status);
    List<ProcessingJob> findByObservationId(Long observationId);
}
