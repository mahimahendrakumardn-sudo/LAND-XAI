package com.landxai.service;

import com.landxai.dto.AlertDTO;
import com.landxai.exception.ResourceNotFoundException;
import com.landxai.model.Alert;
import com.landxai.repository.AlertRepository;
import com.landxai.repository.AlertRecipientRepository;
import com.landxai.repository.SmsNotificationRepository;
import org.springframework.stereotype.Service;
import java.util.List;
import java.util.stream.Collectors;

@Service
public class AlertService {
    private final AlertRepository repo;
    private final AlertRecipientRepository recipientRepo;
    private final SmsNotificationRepository notifRepo;

    public AlertService(AlertRepository repo, AlertRecipientRepository recipientRepo, SmsNotificationRepository notifRepo) {
        this.repo = repo;
        this.recipientRepo = recipientRepo;
        this.notifRepo = notifRepo;
    }
    
    public List<AlertDTO> getAlerts() {
        return repo.findAll().stream().map(this::mapToDto).collect(Collectors.toList());
    }

    public List<AlertDTO> getActiveAlerts() {
        return repo.findByStatus("ACTIVE").stream().map(this::mapToDto).collect(Collectors.toList());
    }

    public AlertDTO getAlertById(Long id) {
        Alert alert = repo.findById(id).orElseThrow(() -> new ResourceNotFoundException("Alert not found: " + id));
        return mapToDto(alert);
    }

    public AlertDTO acknowledgeAlert(Long id) {
        Alert alert = repo.findById(id).orElseThrow(() -> new ResourceNotFoundException("Not found"));
        alert.setStatus("ACKNOWLEDGED");
        return mapToDto(repo.save(alert));
    }

    public AlertDTO resolveAlert(Long id) {
        Alert alert = repo.findById(id).orElseThrow(() -> new ResourceNotFoundException("Not found"));
        alert.setStatus("RESOLVED");
        return mapToDto(repo.save(alert));
    }

    private AlertDTO mapToDto(Alert a) {
        AlertDTO dto = new AlertDTO();
        dto.setId(a.getId());
        dto.setAlertType(a.getAlertType());
        dto.setTitle(a.getTitle());
        dto.setDescription(a.getDescription());
        dto.setMessage(a.getMessage());
        dto.setLatitude(a.getLatitude());
        dto.setLongitude(a.getLongitude());
        dto.setAffectedArea(a.getAffectedArea());
        dto.setObservationStart(a.getObservationStart());
        dto.setObservationEnd(a.getObservationEnd());
        dto.setConfidence(a.getConfidence());
        dto.setSeverity(a.getSeverity());
        dto.setStatus(a.getStatus());
        dto.setNotificationStatus(a.getNotificationStatus());
        dto.setCreatedAt(a.getCreatedAt());
        if (a.getStudyArea() != null) {
            dto.setStudyAreaName(a.getStudyArea().getName());
        }
        return dto;
    }
}
