package com.landxai.service;
import com.landxai.dto.LulcDistributionDTO;
import com.landxai.repository.LulcPredictionRepository;
import com.landxai.repository.LulcProbabilityRepository;
import org.springframework.stereotype.Service;
import java.time.LocalDate;
import java.util.Collections;
import java.util.List;

@Service
public class LulcService {
    private final LulcPredictionRepository predRepo;
    private final LulcProbabilityRepository probRepo;
    public LulcService(LulcPredictionRepository predRepo, LulcProbabilityRepository probRepo) {
        this.predRepo = predRepo;
        this.probRepo = probRepo;
    }
    public List<?> getPredictions(Long studyAreaId, LocalDate date) {
        return predRepo.findByStudyAreaIdAndPredictionDate(studyAreaId, date);
    }
    public List<LulcDistributionDTO> getDistribution(Long studyAreaId) {
        return Collections.emptyList(); // Mock implementation
    }
    public List<?> getProbabilities(Long predictionId) {
        return probRepo.findByPredictionId(predictionId);
    }
}
