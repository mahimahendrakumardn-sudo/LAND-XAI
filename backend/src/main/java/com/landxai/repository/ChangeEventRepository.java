package com.landxai.repository;
import com.landxai.model.ChangeEvent;
import org.springframework.data.jpa.repository.JpaRepository;
import java.time.LocalDate;
import java.util.List;
public interface ChangeEventRepository extends JpaRepository<ChangeEvent, Long> {
    List<ChangeEvent> findByStudyAreaId(Long studyAreaId);
    ChangeEvent findByEventCode(String eventCode);
    List<ChangeEvent> findByChangeType(String changeType);
    List<ChangeEvent> findByPersistenceLevel(String persistenceLevel);
    List<ChangeEvent> findByFirstDetectedDateBetween(LocalDate start, LocalDate end);
}
