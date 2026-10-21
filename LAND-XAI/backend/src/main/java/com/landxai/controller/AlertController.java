package com.landxai.controller;

import com.landxai.dto.ApiResponse;
import com.landxai.dto.AlertDTO;
import com.landxai.service.AlertService;
import org.springframework.web.bind.annotation.*;
import java.util.List;

@RestController
@RequestMapping("/api/alerts")
@CrossOrigin(origins = "*")
public class AlertController {
    private final AlertService service;

    public AlertController(AlertService service) { 
        this.service = service; 
    }
    
    @GetMapping
    public ApiResponse<List<AlertDTO>> getAlerts() {
        return ApiResponse.success(service.getAlerts());
    }

    @GetMapping("/{id}")
    public ApiResponse<AlertDTO> getAlertById(@PathVariable Long id) {
        return ApiResponse.success(service.getAlertById(id));
    }

    @GetMapping("/active")
    public ApiResponse<List<AlertDTO>> getActiveAlerts() {
        return ApiResponse.success(service.getActiveAlerts());
    }

    @PutMapping("/{id}/acknowledge")
    public ApiResponse<AlertDTO> acknowledge(@PathVariable Long id) {
        return ApiResponse.success(service.acknowledgeAlert(id));
    }

    @PutMapping("/{id}/resolve")
    public ApiResponse<AlertDTO> resolve(@PathVariable Long id) {
        return ApiResponse.success(service.resolveAlert(id));
    }
}
