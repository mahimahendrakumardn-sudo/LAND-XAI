package com.landxai.service;
import com.landxai.dto.StudyAreaDTO;
import com.landxai.exception.ResourceNotFoundException;
import com.landxai.model.StudyArea;
import com.landxai.repository.StudyAreaRepository;
import org.springframework.stereotype.Service;
import java.util.List;
import java.util.stream.Collectors;

@Service
public class StudyAreaService {
    private final StudyAreaRepository repository;
    public StudyAreaService(StudyAreaRepository repository) { this.repository = repository; }

    public List<StudyAreaDTO> getAllStudyAreas() {
        return repository.findAll().stream().map(this::mapToDto).collect(Collectors.toList());
    }
    public List<StudyAreaDTO> getByAreaType(String areaType) {
        return repository.findByAreaType(areaType).stream().map(this::mapToDto).collect(Collectors.toList());
    }
    public StudyAreaDTO getById(Long id) {
        return repository.findById(id).map(this::mapToDto).orElseThrow(() -> new ResourceNotFoundException("StudyArea not found"));
    }
    public StudyAreaDTO create(StudyAreaDTO dto) {
        StudyArea entity = new StudyArea();
        entity.setName(dto.getName());
        entity.setAreaType(dto.getAreaType());
        entity.setProperties(dto.getProperties());
        // Simple mock for geometry
        return mapToDto(repository.save(entity));
    }
    public StudyAreaDTO update(Long id, StudyAreaDTO dto) {
        StudyArea entity = repository.findById(id).orElseThrow(() -> new ResourceNotFoundException("StudyArea not found"));
        entity.setName(dto.getName());
        entity.setAreaType(dto.getAreaType());
        return mapToDto(repository.save(entity));
    }
    private StudyAreaDTO mapToDto(StudyArea entity) {
        StudyAreaDTO dto = new StudyAreaDTO();
        dto.setId(entity.getId());
        dto.setName(entity.getName());
        dto.setAreaType(entity.getAreaType());
        dto.setParentId(entity.getParent() != null ? entity.getParent().getId() : null);
        dto.setProperties(entity.getProperties());
        dto.setGeometry(entity.getGeom() != null ? entity.getGeom().toString() : null);
        return dto;
    }
}
