package com.landxai.service;
import com.landxai.dto.TransitionStatDTO;
import com.landxai.repository.TransitionStatisticRepository;
import org.springframework.stereotype.Service;
import java.time.LocalDate;
import java.util.Collections;
import java.util.List;
import java.util.Map;

@Service
public class TransitionService {
    private final TransitionStatisticRepository repo;
    public TransitionService(TransitionStatisticRepository repo) { this.repo = repo; }
    
    public List<TransitionStatDTO> getTransitions(Long studyAreaId, LocalDate start, LocalDate end) {
        return Collections.emptyList();
    }
    public Map<String, Map<String, Double>> getTransitionMatrix(Long studyAreaId, LocalDate start, LocalDate end) {
        return Collections.emptyMap();
    }
}
