package com.landxai.controller;
import com.landxai.dto.ApiResponse;
import com.landxai.dto.HealthResponse;
import com.landxai.service.MlServiceClient;
import org.springframework.web.bind.annotation.*;
import java.time.OffsetDateTime;

@RestController
@RequestMapping("/api/health")
@CrossOrigin(origins = "*")
public class HealthController {
    private final MlServiceClient mlServiceClient;
    public HealthController(MlServiceClient mlServiceClient) { this.mlServiceClient = mlServiceClient; }
    
    @GetMapping
    public ApiResponse<HealthResponse> getHealth() {
        HealthResponse hr = new HealthResponse();
        hr.setStatus("UP");
        hr.setService("land-xai-backend");
        hr.setVersion("1.0.0");
        hr.setTimestamp(OffsetDateTime.now().toString());
        hr.setDatabase(true); // Assuming true
        hr.setMlService("DOWN".equals(mlServiceClient.checkHealth()) ? false : true);
        return ApiResponse.success(hr);
    }
}
