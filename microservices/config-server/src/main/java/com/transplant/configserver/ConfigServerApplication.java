package com.transplant.configserver;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.config.server.EnableConfigServer;

/**
 * 設定サーバーアプリケーション
 * 
 * Spring Cloud Config Server
 * マイクロサービス間の設定管理を提供
 * 
 * @author Transplant Development Team
 */
@SpringBootApplication
@EnableConfigServer
public class ConfigServerApplication {

    public static void main(String[] args) {
        SpringApplication.run(ConfigServerApplication.class, args);
    }
}