package com.landxai.repository;
import com.landxai.model.ModelVersion;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;
public interface ModelVersionRepository extends JpaRepository<ModelVersion, Long> {
    List<ModelVersion> findByModelTypeAndIsActive(String modelType, Boolean isActive);
    ModelVersion findByModelNameAndVersion(String modelName, String version);
}
