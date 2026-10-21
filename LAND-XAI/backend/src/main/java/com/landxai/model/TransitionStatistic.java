package com.landxai.model;

import jakarta.persistence.*;
import lombok.Data;
import java.time.LocalDate;
import java.time.OffsetDateTime;

@Entity
@Table(name = "transition_statistics")
@Data
public class TransitionStatistic {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "study_area_id")
    private StudyArea studyArea;

    private LocalDate periodStart;
    private LocalDate periodEnd;
    
    private String fromClass;
    private String toClass;
    private Double areaSqm;
    
    private OffsetDateTime createdAt;

    @PrePersist
    protected void onCreate() { createdAt = OffsetDateTime.now(); }
}
