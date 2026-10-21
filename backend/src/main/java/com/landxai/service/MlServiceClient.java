package com.landxai.service;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;

@Service
@Slf4j
public class MlServiceClient {
    private final WebClient mlWebClient;
    public MlServiceClient(WebClient mlWebClient) {
        this.mlWebClient = mlWebClient;
    }
    public String checkHealth() {
        try {
            return mlWebClient.get().uri("/health").retrieve().bodyToMono(String.class).block();
        } catch (Exception e) {
            log.error("Failed to connect to ML service", e);
            return "DOWN";
        }
    }
    public void triggerProcessing(Long observationId) {
        log.info("Triggered processing for observation: " + observationId);
    }
}
