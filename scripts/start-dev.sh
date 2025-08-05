#!/bin/bash

# 移植管理システム - マイクロサービス開発環境起動スクリプト
# IBMメインフレームCOBOLからマイクロサービス + Spring Boot + DB2 + Docker環境への移植版

set -e

echo "=========================================="
echo "移植管理システム - マイクロサービス開発環境起動"
echo "=========================================="

# 色付きのログ出力関数
log_info() {
    echo -e "\033[32m[INFO]\033[0m $1"
}

log_warn() {
    echo -e "\033[33m[WARN]\033[0m $1"
}

log_error() {
    echo -e "\033[31m[ERROR]\033[0m $1"
}

# 前提条件チェック
check_prerequisites() {
    log_info "前提条件をチェックしています..."
    
    # Docker チェック
    if ! command -v docker &> /dev/null; then
        log_error "Docker がインストールされていません"
        exit 1
    fi
    
    # Docker Compose チェック
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose がインストールされていません"
        exit 1
    fi
    
    # Java チェック
    if ! command -v java &> /dev/null; then
        log_warn "Java がインストールされていません（ローカル実行時のみ必要）"
    fi
    
    # Gradle チェック
    if ! command -v gradle &> /dev/null; then
        log_warn "Gradle がインストールされていません（ローカル実行時のみ必要）"
    fi
    
    # Node.js チェック
    if ! command -v node &> /dev/null; then
        log_warn "Node.js がインストールされていません（フロントエンド開発時のみ必要）"
    fi
    
    # npm チェック
    if ! command -v npm &> /dev/null; then
        log_warn "npm がインストールされていません（フロントエンド開発時のみ必要）"
    fi
    
    log_info "前提条件チェック完了"
}

# データベース起動
start_databases() {
    log_info "DB2データベースを起動しています..."
    
    cd docker
    
    # 既存のコンテナを停止・削除
    docker-compose down -v 2>/dev/null || true
    
    # データベースコンテナを起動
    docker-compose up -d db2-patient db2-organ
    
    # データベースの起動を待機
    log_info "DB2データベースの起動を待機しています..."
    timeout=300
    counter=0
    
    while [ $counter -lt $timeout ]; do
        if docker-compose exec -T db2-patient /opt/ibm/db2/V11.5/bin/db2 "connect to TRANSPLANT_PATIENT_DEV user db2inst1 using password" &>/dev/null && \
           docker-compose exec -T db2-organ /opt/ibm/db2/V11.5/bin/db2 "connect to TRANSPLANT_ORGAN_DEV user db2inst1 using password" &>/dev/null; then
            log_info "DB2データベースが起動しました"
            break
        fi
        
        sleep 5
        counter=$((counter + 5))
        echo -n "."
    done
    
    if [ $counter -eq $timeout ]; then
        log_error "DB2データベースの起動がタイムアウトしました"
        exit 1
    fi
    
    cd ..
}

# 基盤サービス起動
start_infrastructure_services() {
    log_info "基盤サービスを起動しています..."
    
    cd docker
    
    # Service Registry 起動
    log_info "Service Registry (Eureka) を起動しています..."
    docker-compose up -d service-registry
    
    # Service Registry の起動を待機
    timeout=120
    counter=0
    while [ $counter -lt $timeout ]; do
        if curl -f http://localhost:8761/actuator/health &>/dev/null; then
            log_info "Service Registry が起動しました"
            break
        fi
        
        sleep 5
        counter=$((counter + 5))
        echo -n "."
    done
    
    # Config Server 起動
    log_info "Config Server を起動しています..."
    docker-compose up -d config-server
    
    # Config Server の起動を待機
    timeout=120
    counter=0
    while [ $counter -lt $timeout ]; do
        if curl -f http://localhost:8888/actuator/health &>/dev/null; then
            log_info "Config Server が起動しました"
            break
        fi
        
        sleep 5
        counter=$((counter + 5))
        echo -n "."
    done
    
    cd ..
}

# ビジネスサービス起動
start_business_services() {
    log_info "ビジネスサービスを起動しています..."
    
    cd docker
    
    # 各マイクロサービスを起動
    services=("patient-service" "organ-service" "compatibility-service" "notification-service" "reporting-service")
    
    for service in "${services[@]}"; do
        log_info "$service を起動しています..."
        docker-compose up -d "$service"
        
        # サービスの起動を待機
        port=$(get_service_port "$service")
        timeout=120
        counter=0
        
        while [ $counter -lt $timeout ]; do
            if curl -f "http://localhost:$port/actuator/health" &>/dev/null; then
                log_info "$service が起動しました"
                break
            fi
            
            sleep 5
            counter=$((counter + 5))
            echo -n "."
        done
        
        if [ $counter -eq $timeout ]; then
            log_warn "$service の起動がタイムアウトしました"
        fi
    done
    
    cd ..
}

# API Gateway起動
start_api_gateway() {
    log_info "API Gateway を起動しています..."
    
    cd docker
    
    # API Gateway を起動
    docker-compose up -d api-gateway
    
    # API Gateway の起動を待機
    timeout=120
    counter=0
    while [ $counter -lt $timeout ]; do
        if curl -f http://localhost:8080/actuator/health &>/dev/null; then
            log_info "API Gateway が起動しました"
            break
        fi
        
        sleep 5
        counter=$((counter + 5))
        echo -n "."
    done
    
    cd ..
}

# フロントエンド起動
start_frontend() {
    log_info "フロントエンドを起動しています..."
    
    cd docker
    
    # フロントエンドを起動
    docker-compose up -d frontend
    
    # フロントエンドの起動を待機
    timeout=120
    counter=0
    while [ $counter -lt $timeout ]; do
        if curl -f http://localhost:3000 &>/dev/null; then
            log_info "フロントエンドが起動しました"
            break
        fi
        
        sleep 5
        counter=$((counter + 5))
        echo -n "."
    done
    
    if [ $counter -eq $timeout ]; then
        log_warn "フロントエンドの起動がタイムアウトしました"
    fi
    
    cd ..
}

# 監視ツール起動
start_monitoring() {
    log_info "監視ツールを起動しています..."
    
    cd docker
    
    # Redis, Kafka, Zookeeper を起動
    docker-compose up -d redis zookeeper kafka
    
    # Prometheus と Grafana を起動
    docker-compose up -d prometheus grafana
    
    # Zipkin を起動
    docker-compose up -d zipkin
    
    cd ..
    
    log_info "監視ツールが起動しました"
    log_info "Prometheus: http://localhost:9090"
    log_info "Grafana: http://localhost:3001 (admin/admin)"
    log_info "Zipkin: http://localhost:9411"
}

# サービスポート取得
get_service_port() {
    local service=$1
    case $service in
        "patient-service") echo "8081" ;;
        "organ-service") echo "8082" ;;
        "compatibility-service") echo "8083" ;;
        "notification-service") echo "8084" ;;
        "reporting-service") echo "8085" ;;
        *) echo "8080" ;;
    esac
}

# メイン処理
main() {
    check_prerequisites
    start_databases
    start_infrastructure_services
    start_business_services
    start_api_gateway
    start_frontend
    start_monitoring
    
    echo ""
    echo "=========================================="
    echo "移植管理システム（マイクロサービス）が起動しました！"
    echo "=========================================="
    echo ""
    echo "アクセス先:"
    echo "  - Frontend: http://localhost:3000"
    echo "  - API Gateway: http://localhost:8080"
    echo "  - Service Registry: http://localhost:8761"
    echo "  - Config Server: http://localhost:8888"
    echo "  - Patient Service: http://localhost:8081"
    echo "  - Organ Service: http://localhost:8082"
    echo "  - Compatibility Service: http://localhost:8083"
    echo "  - Notification Service: http://localhost:8084"
    echo "  - Reporting Service: http://localhost:8085"
    echo "  - Prometheus: http://localhost:9090"
    echo "  - Grafana: http://localhost:3001"
    echo "  - Zipkin: http://localhost:9411"
    echo ""
    echo "開発用コマンド:"
    echo "  # フロントエンド開発サーバー（ローカル）"
    echo "  cd frontend && npm install && npm run dev"
    echo ""
    echo "  # バックエンド開発（ローカル）"
    echo "  cd microservices/patient-service && gradle bootRun"
    echo ""
    echo "API使用例:"
    echo "  # 患者登録"
    echo "  curl -X POST http://localhost:8080/api/patients \\"
    echo "    -H \"Content-Type: application/json\" \\"
    echo "    -d '{\"patientId\":\"P011\",\"patientName\":\"山田太郎\",\"patientAge\":35,\"patientGender\":\"M\",\"bloodType\":\"A+\",\"organNeeded\":\"KIDNEY\",\"priorityLevel\":3}'"
    echo ""
    echo "停止するには: ./scripts/stop-dev.sh"
    echo ""
    
    # プロセスをフォアグラウンドで実行
    wait
}

# シグナルハンドリング
trap 'log_info "停止シグナルを受信しました。アプリケーションを停止しています..."; exit 0' SIGINT SIGTERM

# スクリプト実行
main "$@" 