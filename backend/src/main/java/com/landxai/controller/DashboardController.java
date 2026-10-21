package com.landxai.controller;
import com.landxai.dto.ApiResponse;
import com.landxai.dto.DashboardSummaryDTO;
import com.landxai.service.DashboardService;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/dashboard")
@CrossOrigin(origins = "*")
public class DashboardController {
    private final DashboardService service;
    public DashboardController(DashboardService service) { this.service = service; }
    
    @GetMapping
    public ApiResponse<DashboardSummaryDTO> getSummary() {
        return ApiResponse.success(service.getDashboardSummary());
    }
}
