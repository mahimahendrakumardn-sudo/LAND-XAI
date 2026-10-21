package com.landxai.controller;
import com.landxai.dto.ApiResponse;
import com.landxai.service.AiAssistantService;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/assistant")
@CrossOrigin(origins = "*")
public class AiAssistantController {
    private final AiAssistantService service;
    public AiAssistantController(AiAssistantService service) { this.service = service; }
    
    @PostMapping("/query")
    public ApiResponse<String> query(@RequestBody String question) {
        return ApiResponse.success(service.answerQuestion(question));
    }
}
