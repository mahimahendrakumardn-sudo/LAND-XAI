package com.landxai.service;
import com.landxai.dto.DashboardSummaryDTO;
import com.landxai.repository.*;
import org.springframework.stereotype.Service;
import java.util.Collections;

@Service
public class DashboardService {
    private final StudyAreaRepository studyAreaRepo;
    private final SatelliteObservationRepository obsRepo;
    private final ChangeEventRepository changeRepo;
    private final AlertRepository alertRepo;

    public DashboardService(StudyAreaRepository studyAreaRepo, SatelliteObservationRepository obsRepo,
                            ChangeEventRepository changeRepo, AlertRepository alertRepo) {
        this.studyAreaRepo = studyAreaRepo;
        this.obsRepo = obsRepo;
        this.changeRepo = changeRepo;
        this.alertRepo = alertRepo;
    }
    public DashboardSummaryDTO getDashboardSummary() {
        DashboardSummaryDTO dto = new DashboardSummaryDTO();
        dto.setTotalStudyAreas(studyAreaRepo.count());
        dto.setTotalObservations(obsRepo.count());
        dto.setTotalChangeEvents(changeRepo.count());
        dto.setTotalAlerts(alertRepo.count());
        dto.setActiveAlerts((long) alertRepo.findByStatus("ACTIVE").size());
        dto.setRecentEvents(Collections.emptyList());
        dto.setLulcDistribution(Collections.emptyMap());
        dto.setRiskDistribution(Collections.emptyMap());
        return dto;
    }
}
