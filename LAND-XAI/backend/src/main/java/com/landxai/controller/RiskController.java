package com.landxai.controller;
import com.landxai.dto.ApiResponse;
import com.landxai.dto.RiskPredictionDTO;
import com.landxai.service.RiskService;
import org.springframework.web.bind.annotation.*;
import java.util.List;

@RestController
@RequestMapping("/api/risk")
@CrossOrigin(origins = "*")
public class RiskController {
    private final RiskService service;
    public RiskController(RiskService service) { this.service = service; }
    
    @GetMapping("/predictions")
    public ApiResponse<List<RiskPredictionDTO>> getPredictions(@RequestParam(required=false) Long studyAreaId) {
        if(studyAreaId != null) return ApiResponse.success(service.getRiskByArea(studyAreaId));
        return ApiResponse.success(service.getRiskPredictions());
    }
    @GetMapping("/hotspots")
    public ApiResponse<List<?>> getHotspots(@RequestParam Long studyAreaId) {
        return ApiResponse.success(service.getHotspots(studyAreaId));
    }
}
