package com.landxai.controller;
import com.landxai.dto.ApiResponse;
import com.landxai.dto.ChangeEventDTO;
import com.landxai.service.ChangeEventService;
import org.springframework.web.bind.annotation.*;
import java.time.LocalDate;
import java.util.List;

@RestController
@RequestMapping("/api/change-events")
@CrossOrigin(origins = "*")
public class ChangeEventController {
    private final ChangeEventService service;
    public ChangeEventController(ChangeEventService service) { this.service = service; }
    
    @GetMapping
    public ApiResponse<List<ChangeEventDTO>> getEvents(@RequestParam(required=false) String type, @RequestParam(required=false) String start, @RequestParam(required=false) String end) {
        if(start != null && end != null) return ApiResponse.success(service.getByFilter(type, LocalDate.parse(start), LocalDate.parse(end)));
        return ApiResponse.success(service.getEvents());
    }
    @GetMapping("/{id}")
    public ApiResponse<ChangeEventDTO> getById(@PathVariable Long id) {
        return ApiResponse.success(service.getEventDetails(id));
    }
}
