package com.landxai.config;

import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import jakarta.annotation.PostConstruct;

@Configuration
@Slf4j
public class OpenAiConfig {

    @Value("${landxai.openai.api-key:}")
    private String apiKey;

    @PostConstruct
    public void init() {
        if (apiKey == null || apiKey.trim().isEmpty()) {
            log.warn("OpenAI API Key is not configured. AI Assistant features will be unavailable.");
        }
    }

    public boolean isAiAvailable() {
        return apiKey != null && !apiKey.trim().isEmpty();
    }

    @Bean
    public String openAiApiKey() {
        return apiKey;
    }
}
