package com.landxai.repository;
import com.landxai.model.TransitionStatistic;
import org.springframework.data.jpa.repository.JpaRepository;
import java.time.LocalDate;
import java.util.List;
public interface TransitionStatisticRepository extends JpaRepository<TransitionStatistic, Long> {
    List<TransitionStatistic> findByStudyAreaIdAndPeriodStartAndPeriodEnd(Long studyAreaId, LocalDate start, LocalDate end);
}
