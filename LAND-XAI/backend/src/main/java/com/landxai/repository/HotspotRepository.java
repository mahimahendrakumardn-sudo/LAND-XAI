package com.landxai.repository;
import com.landxai.model.Hotspot;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;
public interface HotspotRepository extends JpaRepository<Hotspot, Long> {
    List<Hotspot> findByStudyAreaId(Long studyAreaId);
    List<Hotspot> findByHotspotLevel(String hotspotLevel);
}
