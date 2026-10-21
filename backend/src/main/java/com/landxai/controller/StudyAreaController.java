package com.landxai.controller;
import com.landxai.dto.ApiResponse;
import com.landxai.dto.StudyAreaDTO;
import com.landxai.service.StudyAreaService;
import org.springframework.web.bind.annotation.*;
import java.util.List;

@RestController
@RequestMapping("/api/study-areas")
@CrossOrigin(origins = "*")
public class StudyAreaController {
    private final StudyAreaService service;
    public StudyAreaController(StudyAreaService service) { this.service = service; }
    
    @GetMapping
    public ApiResponse<List<StudyAreaDTO>> getAll() {
        return ApiResponse.success(service.getAllStudyAreas());
    }
    @GetMapping("/{id}")
    public ApiResponse<StudyAreaDTO> getById(@PathVariable Long id) {
        return ApiResponse.success(service.getById(id));
    }
    @GetMapping("/type/{type}")
    public ApiResponse<List<StudyAreaDTO>> getByType(@PathVariable String type) {
        return ApiResponse.success(service.getByAreaType(type));
    }
    @PostMapping
    public ApiResponse<StudyAreaDTO> create(@RequestBody StudyAreaDTO dto) {
        return ApiResponse.success(service.create(dto));
    }
}
