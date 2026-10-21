package com.landxai.repository;
import com.landxai.model.ValidationResult;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;
public interface ValidationResultRepository extends JpaRepository<ValidationResult, Long> {
    List<ValidationResult> findByModelVersionId(Long modelVersionId);
    List<ValidationResult> findByValidationType(String validationType);
}
