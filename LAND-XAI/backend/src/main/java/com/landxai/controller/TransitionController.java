package com.landxai.controller;
import com.landxai.dto.ApiResponse;
import com.landxai.dto.TransitionStatDTO;
import com.landxai.service.TransitionService;
import org.springframework.web.bind.annotation.*;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/transitions")
@CrossOrigin(origins = "*")
public class TransitionController {
    private final TransitionService service;
    public TransitionController(TransitionService service) { this.service = service; }
    
    @GetMapping("/statistics")
    public ApiResponse<List<TransitionStatDTO>> getStatistics(@RequestParam Long studyAreaId, @RequestParam String start, @RequestParam String end) {
        return ApiResponse.success(service.getTransitions(studyAreaId, LocalDate.parse(start), LocalDate.parse(end)));
    }
    @GetMapping("/matrix")
    public ApiResponse<Map<String, Map<String, Double>>> getMatrix(@RequestParam Long studyAreaId, @RequestParam String start, @RequestParam String end) {
        return ApiResponse.success(service.getTransitionMatrix(studyAreaId, LocalDate.parse(start), LocalDate.parse(end)));
    }
}
