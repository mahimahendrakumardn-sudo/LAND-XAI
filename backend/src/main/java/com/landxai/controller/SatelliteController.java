package com.landxai.controller;
import com.landxai.dto.ApiResponse;
import com.landxai.dto.SatelliteObservationDTO;
import com.landxai.service.SatelliteObservationService;
import org.springframework.web.bind.annotation.*;
import java.time.LocalDate;
import java.util.List;

@RestController
@RequestMapping("/api/satellite")
@CrossOrigin(origins = "*")
public class SatelliteController {
    private final SatelliteObservationService service;
    public SatelliteController(SatelliteObservationService service) { this.service = service; }
    
    @GetMapping
    public ApiResponse<List<SatelliteObservationDTO>> getObservations() {
        return ApiResponse.success(service.getObservations());
    }
    @GetMapping("/area/{studyAreaId}")
    public ApiResponse<List<SatelliteObservationDTO>> getByArea(@PathVariable Long studyAreaId) {
        return ApiResponse.success(service.getByStudyArea(studyAreaId));
    }
    @GetMapping("/range")
    public ApiResponse<List<SatelliteObservationDTO>> getByRange(@RequestParam String source, @RequestParam String start, @RequestParam String end) {
        return ApiResponse.success(service.getByDateRange(source, LocalDate.parse(start), LocalDate.parse(end)));
    }
}
