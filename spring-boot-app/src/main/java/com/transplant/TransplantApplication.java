package com.transplant;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cache.annotation.EnableCaching;
import org.springframework.data.jpa.repository.config.EnableJpaAuditing;
import org.springframework.scheduling.annotation.EnableAsync;

/**
 * 移植管理システム - Spring Bootアプリケーション
 * 
 * IBMメインフレームCOBOLシステムから移植された移植管理システム
 * 
 * @author Transplant Development Team
 * @version 1.0.0
 */
@SpringBootApplication
@EnableJpaAuditing
@EnableCaching
@EnableAsync
public class TransplantApplication {

    public static void main(String[] args) {
        SpringApplication.run(TransplantApplication.class, args);
    }
}