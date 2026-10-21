package com.landxai.service;
import com.landxai.dto.ChangeEventDTO;
import com.landxai.exception.ResourceNotFoundException;
import com.landxai.model.ChangeEvent;
import com.landxai.repository.ChangeEventRepository;
import org.springframework.stereotype.Service;
import java.time.LocalDate;
import java.util.List;
import java.util.stream.Collectors;

@Service
public class ChangeEventService {
    private final ChangeEventRepository repo;
    public ChangeEventService(ChangeEventRepository repo) { this.repo = repo; }
    
    public List<ChangeEventDTO> getEvents() {
        return repo.findAll().stream().map(this::mapToDto).collect(Collectors.toList());
    }
    public List<ChangeEventDTO> getByStudyArea(Long studyAreaId) {
        return repo.findByStudyAreaId(studyAreaId).stream().map(this::mapToDto).collect(Collectors.toList());
    }
    public List<ChangeEventDTO> getByFilter(String changeType, LocalDate start, LocalDate end) {
        return repo.findByFirstDetectedDateBetween(start, end).stream()
                .filter(e -> changeType == null || changeType.equals(e.getChangeType()))
                .map(this::mapToDto).collect(Collectors.toList());
    }
    public ChangeEventDTO getEventDetails(Long id) {
        return repo.findById(id).map(this::mapToDto).orElseThrow(() -> new ResourceNotFoundException("Not found"));
    }
    private ChangeEventDTO mapToDto(ChangeEvent e) {
        ChangeEventDTO dto = new ChangeEventDTO();
        dto.setId(e.getId());
        dto.setEventCode(e.getEventCode());
        if(e.getStudyArea() != null) {
            dto.setStudyAreaId(e.getStudyArea().getId());
            dto.setStudyAreaName(e.getStudyArea().getName());
        }
        dto.setPreviousClass(e.getPreviousClass());
        dto.setCurrentClass(e.getCurrentClass());
        dto.setTrajectory(e.getTrajectory());
        dto.setChangeType(e.getChangeType());
        dto.setPersistenceLevel(e.getPersistenceLevel());
        dto.setFirstDetectedDate(e.getFirstDetectedDate());
        dto.setConfirmedDate(e.getConfirmedDate());
        dto.setConfidence(e.getConfidence());
        dto.setSeverity(e.getSeverity());
        return dto;
    }
}
