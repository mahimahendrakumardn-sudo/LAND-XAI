package com.landxai.dto;
import lombok.Data;
@Data
public class TransitionStatDTO {
    private String fromClass;
    private String toClass;
    private Double areaSqm;
    private Double areaPct;
    private Double annualRate;
}
