package com.landxai.service;
import com.landxai.dto.RiskPredictionDTO;
import com.landxai.repository.RiskPredictionRepository;
import com.landxai.repository.HotspotRepository;
import org.springframework.stereotype.Service;
import java.util.Collections;
import java.util.List;

@Service
public class RiskService {
    private final RiskPredictionRepository riskRepo;
    private final HotspotRepository hotspotRepo;
    public RiskService(RiskPredictionRepository riskRepo, HotspotRepository hotspotRepo) {
        this.riskRepo = riskRepo;
        this.hotspotRepo = hotspotRepo;
    }
    public List<RiskPredictionDTO> getRiskPredictions() {
        return Collections.emptyList();
    }
    public List<RiskPredictionDTO> getRiskByArea(Long studyAreaId) {
        return Collections.emptyList();
    }
    public List<?> getHotspots(Long studyAreaId) {
        return hotspotRepo.findByStudyAreaId(studyAreaId);
    }
}
