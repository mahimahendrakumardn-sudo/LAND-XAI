package com.landxai.repository;

import com.landxai.model.SmsNotification;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.util.List;

@Repository
public interface SmsNotificationRepository extends JpaRepository<SmsNotification, Long> {
    List<SmsNotification> findByAlertId(Long alertId);
    List<SmsNotification> findByStatus(String status);
}
