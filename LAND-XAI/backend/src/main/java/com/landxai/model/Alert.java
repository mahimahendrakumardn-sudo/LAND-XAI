package com.landxai.model;

import jakarta.persistence.*;
import lombok.Data;
import java.time.OffsetDateTime;

@Entity
@Table(name = "alerts")
@Data
public class Alert {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "alert_type", nullable = false)
    private String alertType;

    private String severity;
    private String title;
    private String description;

    @Column(columnDefinition = "TEXT")
    private String message;

    private Double latitude;
    private Double longitude;

    @Column(name = "affected_area")
    private Double affectedArea;

    @Column(name = "observation_start")
    private String observationStart;

    @Column(name = "observation_end")
    private String observationEnd;

    private Double confidence;

    private String status;

    @Column(name = "notification_status")
    private String notificationStatus;

    private String fingerprint;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "study_area_id")
    private StudyArea studyArea;
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "change_event_id")
    private ChangeEvent changeEvent;

    @Column(name = "created_at")
    private OffsetDateTime createdAt;

    @Column(name = "updated_at")
    private OffsetDateTime updatedAt;

    @PrePersist
    protected void onCreate() { 
        createdAt = OffsetDateTime.now(); 
        updatedAt = OffsetDateTime.now(); 
        if (status == null) status = "ACTIVE";
    }

    @PreUpdate
    protected void onUpdate() { 
        updatedAt = OffsetDateTime.now(); 
    }
}
