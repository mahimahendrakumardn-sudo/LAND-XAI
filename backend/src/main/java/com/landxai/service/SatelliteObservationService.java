package com.landxai.service;
import com.landxai.dto.SatelliteObservationDTO;
import com.landxai.repository.SatelliteObservationRepository;
import com.landxai.model.SatelliteObservation;
import org.springframework.stereotype.Service;
import java.time.LocalDate;
import java.util.List;
import java.util.stream.Collectors;

@Service
public class SatelliteObservationService {
    private final SatelliteObservationRepository repo;
    public SatelliteObservationService(SatelliteObservationRepository repo) { this.repo = repo; }
    
    public List<SatelliteObservationDTO> getObservations() {
        return repo.findAll().stream().map(this::mapToDto).collect(Collectors.toList());
    }
    public List<SatelliteObservationDTO> getByStudyArea(Long studyAreaId) {
        return repo.findByStudyAreaId(studyAreaId).stream().map(this::mapToDto).collect(Collectors.toList());
    }
    public List<SatelliteObservationDTO> getByDateRange(String source, LocalDate start, LocalDate end) {
        return repo.findBySourceAndAcquisitionDateBetween(source, start, end).stream().map(this::mapToDto).collect(Collectors.toList());
    }
    private SatelliteObservationDTO mapToDto(SatelliteObservation entity) {
        SatelliteObservationDTO dto = new SatelliteObservationDTO();
        dto.setId(entity.getId());
        dto.setSource(entity.getSource());
        dto.setSceneId(entity.getSceneId());
        dto.setAcquisitionDate(entity.getAcquisitionDate());
        dto.setCloudCoverPct(entity.getCloudCoverPct());
        dto.setQualityScore(entity.getQualityScore());
        dto.setProcessingStatus(entity.getProcessingStatus());
        return dto;
    }
}
