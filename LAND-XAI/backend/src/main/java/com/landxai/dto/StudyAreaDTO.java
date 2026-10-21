package com.landxai.dto;
import lombok.Data;
@Data
public class StudyAreaDTO {
    private Long id;
    private String name;
    private String areaType;
    private Long parentId;
    private String properties;
    private String geometry;
}
