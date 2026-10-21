package com.landxai.model;

import jakarta.persistence.*;
import lombok.Data;
import org.locationtech.jts.geom.Geometry;
import java.time.LocalDate;
import java.time.OffsetDateTime;

@Entity
@Table(name = "hotspots")
@Data
public class Hotspot {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "study_area_id")
    private StudyArea studyArea;

    @Column(columnDefinition = "geometry")
    private Geometry geom;

    private String hotspotLevel;
    private LocalDate identifiedDate;
    
    private OffsetDateTime createdAt;

    @PrePersist
    protected void onCreate() { createdAt = OffsetDateTime.now(); }
}
