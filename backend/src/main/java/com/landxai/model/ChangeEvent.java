package com.landxai.model;

import jakarta.persistence.*;
import lombok.Data;
import org.locationtech.jts.geom.Geometry;
import java.time.LocalDate;
import java.time.OffsetDateTime;

@Entity
@Table(name = "change_events")
@Data
public class ChangeEvent {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String eventCode;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "study_area_id")
    private StudyArea studyArea;

    @Column(columnDefinition = "geometry")
    private Geometry geom;

    private String previousClass;
    private String currentClass;
    private String trajectory;
    private String changeType;
    private String persistenceLevel;
    
    private LocalDate firstDetectedDate;
    private LocalDate confirmedDate;
    
    private Double confidence;
    private String severity;

    private OffsetDateTime createdAt;
    private OffsetDateTime updatedAt;

    @PrePersist
    protected void onCreate() { createdAt = OffsetDateTime.now(); updatedAt = OffsetDateTime.now(); }
    @PreUpdate
    protected void onUpdate() { updatedAt = OffsetDateTime.now(); }
}
