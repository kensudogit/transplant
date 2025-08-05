# マルチステージビルド
FROM maven:3.9.5-openjdk-17 AS build

# 作業ディレクトリを設定
WORKDIR /app

# Maven設定ファイルをコピー
COPY pom.xml .

# 依存関係をダウンロード
RUN mvn dependency:go-offline -B

# ソースコードをコピー
COPY src ./src

# アプリケーションをビルド
RUN mvn clean package -DskipTests

# 実行ステージ
FROM openjdk:17-jre-slim

# メタデータを設定
LABEL maintainer="Transplant Development Team"
LABEL version="1.0.0"
LABEL description="移植管理システム - Spring Boot移植版"

# 作業ディレクトリを設定
WORKDIR /app

# 必要なパッケージをインストール
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# アプリケーションユーザーを作成
RUN groupadd -r appuser && useradd -r -g appuser appuser

# JARファイルをコピー
COPY --from=build /app/target/transplant-management-system-*.jar app.jar

# ログディレクトリを作成
RUN mkdir -p /app/logs && chown -R appuser:appuser /app

# ユーザーを変更
USER appuser

# ヘルスチェックを設定
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8080/actuator/health || exit 1

# ポートを公開
EXPOSE 8080

# JVMオプションを設定
ENV JAVA_OPTS="-Xms512m -Xmx1024m -XX:+UseG1GC -XX:+UseContainerSupport"

# アプリケーションを起動
ENTRYPOINT ["sh", "-c", "java $JAVA_OPTS -jar app.jar"] 