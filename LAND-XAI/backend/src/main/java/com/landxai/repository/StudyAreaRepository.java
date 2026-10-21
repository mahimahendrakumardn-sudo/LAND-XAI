package com.landxai.repository;
import com.landxai.model.StudyArea;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;
public interface StudyAreaRepository extends JpaRepository<StudyArea, Long> {
    List<StudyArea> findByAreaType(String areaType);
    List<StudyArea> findByParentId(Long parentId);
    List<StudyArea> findByName(String name);
}
