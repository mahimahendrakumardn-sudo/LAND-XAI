package com.landxai.controller;
import com.landxai.dto.ApiResponse;
import com.landxai.dto.LulcDistributionDTO;
import com.landxai.service.LulcService;
import org.springframework.web.bind.annotation.*;
import java.time.LocalDate;
import java.util.List;

@RestController
@RequestMapping("/api/lulc")
@CrossOrigin(origins = "*")
public class LulcController {
    private final LulcService service;
    public LulcController(LulcService service) { this.service = service; }
    
    @GetMapping("/predictions")
    public ApiResponse<List<?>> getPredictions(@RequestParam Long studyAreaId, @RequestParam String date) {
        return ApiResponse.success(service.getPredictions(studyAreaId, LocalDate.parse(date)));
    }
    @GetMapping("/distribution")
    public ApiResponse<List<LulcDistributionDTO>> getDistribution(@RequestParam Long studyAreaId) {
        return ApiResponse.success(service.getDistribution(studyAreaId));
    }
    @GetMapping("/probabilities/{predictionId}")
    public ApiResponse<List<?>> getProbabilities(@PathVariable Long predictionId) {
        return ApiResponse.success(service.getProbabilities(predictionId));
    }
}
