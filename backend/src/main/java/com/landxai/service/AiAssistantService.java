package com.landxai.service;
import com.landxai.config.OpenAiConfig;
import org.springframework.stereotype.Service;

@Service
public class AiAssistantService {
    private final OpenAiConfig openAiConfig;
    public AiAssistantService(OpenAiConfig openAiConfig) {
        this.openAiConfig = openAiConfig;
    }
    public String answerQuestion(String question) {
        if (!openAiConfig.isAiAvailable()) {
            return "AI assistant not configured.";
        }
        return "I am unable to answer that right now, but I will in the future based on database data.";
    }
}
