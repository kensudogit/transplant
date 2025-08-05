#!/bin/bash

# 移植管理システム - 開発環境停止スクリプト

set -e

echo "=========================================="
echo "移植管理システム - 開発環境停止"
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

# Spring Bootアプリケーション停止
stop_application() {
    log_info "Spring Bootアプリケーションを停止しています..."
    
    # アプリケーションのプロセスを検索して停止
    pids=$(pgrep -f "spring-boot:run" || true)
    
    if [ -n "$pids" ]; then
        echo "$pids" | xargs kill -TERM
        log_info "Spring Bootアプリケーションを停止しました"
    else
        log_warn "Spring Bootアプリケーションのプロセスが見つかりませんでした"
    fi
}

# Dockerコンテナ停止
stop_containers() {
    log_info "Dockerコンテナを停止しています..."
    
    cd docker
    
    # すべてのコンテナを停止
    docker-compose down
    
    cd ..
    
    log_info "Dockerコンテナを停止しました"
}

# リソースクリーンアップ
cleanup() {
    log_info "リソースをクリーンアップしています..."
    
    # 未使用のDockerリソースを削除
    docker system prune -f
    
    log_info "リソースクリーンアップ完了"
}

# メイン処理
main() {
    stop_application
    stop_containers
    cleanup
    
    echo ""
    echo "=========================================="
    echo "移植管理システムを停止しました"
    echo "=========================================="
    echo ""
}

# スクリプト実行
main "$@" 