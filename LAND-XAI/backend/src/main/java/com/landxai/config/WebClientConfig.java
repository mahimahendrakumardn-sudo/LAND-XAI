package com.landxai.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.reactive.function.client.WebClient;

@Configuration
public class WebClientConfig {

    @Value("${landxai.ml-service.url:http://localhost:8000}")
    private String mlServiceUrl;

    @Bean
    public WebClient.Builder webClientBuilder() {
        return WebClient.builder();
    }

    @Bean
    public WebClient mlWebClient(WebClient.Builder builder) {
        return builder.baseUrl(mlServiceUrl).build();
    }
}
