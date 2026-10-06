# Mainframe Modernization — Transplant Management System

> **COBOL-to-Cloud Migration** — IBM z/OS / COBOL / CICS / DB2で構成された移植管理システムを、Java / Spring BootマイクロサービスとAWSへ段階移行するアーキテクチャ検証プロジェクトです。
>
> **Stack:** COBOL · CICS · DB2 · Java 17 · Spring Boot · Spring Cloud · React · Next.js · Kafka · Docker · Kubernetes · AWS

## Migration Architecture

```text
IBM z/OS
COBOL + CICS + JCL + DB2
          │
          ▼
Domain decomposition
          │
          ├── Patient Service
          ├── Organ Service
          ├── Compatibility Service
          ├── Notification Service
          └── Reporting Service
          │
          ▼
Spring Cloud / Kafka / DB2
          │
          ▼
Docker / Kubernetes / AWS
```

## Engineering Focus

- COBOL / CICS業務資産のドメイン分解
- モノリスからマイクロサービスへの段階移行
- DB2資産を考慮したデータ移行
- Saga / CQRS / Event Sourcingを含む分散設計
- Kafkaによるイベント駆動連携
- OAuth2 / JWT / mTLSを含むセキュリティ
- Kubernetes / AWSを利用したクラウド移行

## Portfolio Context

This repository represents the **Legacy Modernization / Mainframe Migration** track and extends the ANDPAD architecture-migration series into COBOL, CICS and DB2 modernization.

## 概要
移植管理システム - IBMメインフレームCOBOLからマイクロサービス + Spring Boot + DB2 + AWS + Docker環境への移植プロジェクト

## 移植元環境
- **プラットフォーム**: IBM z/OS
- **言語**: COBOL (Enterprise COBOL for z/OS)
- **データベース**: IBM DB2 for z/OS
- **トランザクション処理**: CICS Transaction Server
- **JCL**: z/OS Job Control Language

## 移植先環境（マイクロサービス）
- **プラットフォーム**: AWS Cloud
- **バックエンド言語**: Java 17
- **バックエンドフレームワーク**: Spring Boot 3.x + Spring Cloud
- **フロントエンド**: React 18 + Next.js 14
- **パッケージ管理**: Gradle (バックエンド) + npm/yarn (フロントエンド)
- **データベース**: IBM DB2 on AWS
- **コンテナ**: Docker + Kubernetes
- **オーケストレーション**: Docker Compose / AWS EKS
- **API Gateway**: Spring Cloud Gateway
- **サービスディスカバリ**: Eureka
- **設定管理**: Spring Cloud Config
- **CI/CD**: GitHub Actions

## マイクロサービス構成

### 1. API Gateway Service
- **ポート**: 8080
- **責任**: ルーティング、認証、レート制限
- **技術**: Spring Cloud Gateway

### 2. Patient Management Service
- **ポート**: 8081
- **責任**: 患者情報の管理
- **データベース**: DB2 (PATIENTSテーブル)
- **技術**: Spring Boot + Spring Data JPA

### 3. Organ Management Service
- **ポート**: 8082
- **責任**: 臓器情報の管理
- **データベース**: DB2 (ORGANSテーブル)
- **技術**: Spring Boot + Spring Data JPA

### 4. Compatibility Service
- **ポート**: 8083
- **責任**: 適合性チェック、マッチング
- **データベース**: DB2 (COMPATIBILITYテーブル)
- **技術**: Spring Boot + ビジネスロジック

### 5. Notification Service
- **ポート**: 8084
- **責任**: 通知送信（メール、SMS）
- **技術**: Spring Boot + AWS SES/SNS

### 6. Reporting Service
- **ポート**: 8085
- **責任**: レポート生成、統計
- **技術**: Spring Boot + Apache POI

### 7. Service Registry (Eureka)
- **ポート**: 8761
- **責任**: サービスディスカバリ
- **技術**: Spring Cloud Netflix Eureka

### 8. Config Server
- **ポート**: 8888
- **責任**: 設定管理
- **技術**: Spring Cloud Config

### 9. Frontend Application (React + Next.js)
- **ポート**: 3000
- **責任**: ユーザーインターフェース
- **技術**: React 18 + Next.js 14 + TypeScript

## プロジェクト構造
```
transplant/
├── src/
│   ├── cobol/           # 元COBOLソースプログラム
│   └── jcl/             # 元JCLジョブ
├── microservices/       # マイクロサービス群
│   ├── api-gateway/     # API Gateway
│   ├── patient-service/ # 患者管理サービス
│   ├── organ-service/   # 臓器管理サービス
│   ├── compatibility-service/ # 適合性チェックサービス
│   ├── notification-service/  # 通知サービス
│   ├── reporting-service/     # レポートサービス
│   ├── service-registry/      # サービスレジストリ
│   └── config-server/         # 設定サーバー
├── frontend/            # フロントエンドアプリケーション
│   ├── src/
│   │   ├── app/         # Next.js App Router
│   │   ├── components/  # React コンポーネント
│   │   ├── lib/         # ユーティリティ
│   │   ├── hooks/       # カスタムフック
│   │   ├── types/       # TypeScript型定義
│   │   └── styles/      # CSS/SCSS
│   ├── public/          # 静的ファイル
│   ├── package.json
│   ├── next.config.js
│   └── tailwind.config.js
├── shared/              # 共有ライブラリ
│   ├── common-dto/      # 共通DTO
│   ├── common-utils/    # 共通ユーティリティ
│   └── common-security/ # 共通セキュリティ
├── database/
│   ├── ddl/             # DB2 DDL
│   ├── data/            # サンプルデータ
│   └── migration/       # Flywayマイグレーション
├── docker/
│   ├── docker-compose.yml
│   ├── kubernetes/      # Kubernetes設定
│   └── db2/
├── aws/
│   ├── terraform/       # Infrastructure as Code
│   └── cloudformation/  # CloudFormationテンプレート
├── docs/
│   ├── migration/       # 移植設計書
│   ├── api/             # API仕様書
│   └── deployment/      # デプロイメントガイド
└── scripts/
    ├── build.sh
    ├── deploy.sh
    └── migrate.sh
```

## マイクロサービス間通信

### 同期通信
- **REST API**: サービス間の直接通信
- **OpenFeign**: 宣言的HTTPクライアント

### 非同期通信
- **Apache Kafka**: イベント駆動アーキテクチャ
- **Spring Cloud Stream**: メッセージング抽象化

### イベント例
- `PatientRegisteredEvent`: 患者登録イベント
- `OrganAvailableEvent`: 臓器利用可能イベント
- `CompatibilityMatchEvent`: 適合性マッチイベント

## データベース設計

### データベース分割戦略
- **Patient DB**: 患者関連データ
- **Organ DB**: 臓器関連データ
- **Compatibility DB**: 適合性関連データ
- **Shared DB**: 共通マスターデータ

### データ整合性
- **Saga Pattern**: 分散トランザクション管理
- **Event Sourcing**: イベントソーシング
- **CQRS**: コマンド・クエリ責任分離

## セキュリティ

### 認証・認可
- **OAuth2 + JWT**: トークンベース認証
- **Spring Security**: セキュリティフレームワーク
- **Keycloak**: アイデンティティ管理

### 通信セキュリティ
- **HTTPS/TLS**: 暗号化通信
- **mTLS**: 相互TLS認証
- **API Key**: API認証

## 監視・運用

### 分散トレーシング
- **Zipkin**: 分散トレーシング
- **Sleuth**: Spring Cloud Sleuth

### メトリクス・ログ
- **Prometheus**: メトリクス収集
- **Grafana**: 可視化
- **ELK Stack**: ログ管理

### ヘルスチェック
- **Spring Boot Actuator**: ヘルスチェック
- **Circuit Breaker**: サーキットブレーカー

## デプロイメント

### 開発環境
- **Docker Compose**: ローカル開発
- **Minikube**: ローカルKubernetes

### 本番環境
- **AWS EKS**: Kubernetesクラスター
- **AWS RDS**: マネージドDB2
- **AWS ALB**: ロードバランサー

## 移植計画

### Phase 1: 基盤構築
- [x] マイクロサービスアーキテクチャ設計
- [x] サービスレジストリ・設定サーバー構築
- [x] API Gateway構築
- [ ] 共通ライブラリ作成
- [ ] フロントエンド基盤構築

### Phase 2: サービス分割
- [ ] 患者管理サービス実装
- [ ] 臓器管理サービス実装
- [ ] 適合性チェックサービス実装
- [ ] 通知サービス実装

### Phase 3: フロントエンド開発
- [ ] React + Next.js アプリケーション構築
- [ ] 患者管理UI実装
- [ ] 臓器管理UI実装
- [ ] ダッシュボード実装

### Phase 4: 統合・テスト
- [ ] サービス間通信実装
- [ ] 分散トレーシング設定
- [ ] 統合テスト実装
- [ ] パフォーマンステスト

### Phase 5: デプロイ・運用
- [ ] Kubernetes設定
- [ ] CI/CDパイプライン構築
- [ ] 監視・アラート設定
- [ ] 本番環境デプロイ

## 技術スタック

### バックエンド
- **Java 17**: メイン言語
- **Spring Boot 3.x**: フレームワーク
- **Spring Cloud**: マイクロサービスフレームワーク
- **Spring Data JPA**: データアクセス
- **Spring Security**: セキュリティ
- **DB2**: データベース
- **Flyway**: データベースマイグレーション
- **Gradle**: ビルドツール

### フロントエンド
- **React 18**: UIライブラリ
- **Next.js 14**: フレームワーク
- **TypeScript**: 型安全なJavaScript
- **Tailwind CSS**: CSSフレームワーク
- **React Query**: データフェッチング
- **Zustand**: 状態管理
- **npm/yarn**: パッケージ管理

### インフラストラクチャ
- **Docker**: コンテナ化
- **Kubernetes**: オーケストレーション
- **AWS**: クラウドプラットフォーム
- **AWS EKS**: Kubernetesサービス
- **AWS RDS**: マネージドDB2
- **AWS ALB**: ロードバランサー

### 開発・運用
- **Gradle**: バックエンドビルドツール
- **npm/yarn**: フロントエンドパッケージ管理
- **JUnit 5**: テストフレームワーク
- **Jest**: フロントエンドテスト
- **Swagger**: APIドキュメント
- **GitHub Actions**: CI/CD
- **Prometheus + Grafana**: 監視

## 開発環境セットアップ

### 前提条件
- Java 17以上
- Gradle 8.0以上
- Node.js 18以上
- npm または yarn
- Docker & Docker Compose
- AWS CLI

### ローカル環境起動
```bash
# プロジェクトクローン
git clone <repository-url>
cd transplant

# 全サービス起動
./scripts/start-dev.sh

# フロントエンド開発サーバー起動
cd frontend
npm install
npm run dev
```

### サービスアクセス
- **Frontend**: http://localhost:3000
- **API Gateway**: http://localhost:8080
- **Patient Service**: http://localhost:8081
- **Organ Service**: http://localhost:8082
- **Eureka**: http://localhost:8761
- **Config Server**: http://localhost:8888

## 移植マッピング

### COBOL → マイクロサービス マッピング
| COBOL構造 | マイクロサービス対応 |
|-----------|---------------------|
| PATIENT.cbl | Patient Management Service |
| ORGAN.cbl | Organ Management Service |
| 適合性チェック | Compatibility Service |
| 通知機能 | Notification Service |
| レポート機能 | Reporting Service |
| 画面制御 | React + Next.js Frontend |

### 機能マッピング
| COBOL機能 | マイクロサービス対応 |
|-----------|---------------------|
| 患者登録 | POST /api/patients (Patient Service) |
| 臓器登録 | POST /api/organs (Organ Service) |
| 適合性チェック | POST /api/compatibility (Compatibility Service) |
| 通知送信 | POST /api/notifications (Notification Service) |
| 画面表示 | React Components + Next.js Pages |

## パフォーマンス考慮事項
- サービス間通信の最適化
- データベース接続プールの設定
- キャッシュ戦略の実装
- 負荷分散の設定
- フロントエンドのSSR/SSG最適化

## セキュリティ考慮事項
- サービス間認証の実装
- API Gateway でのセキュリティ制御
- データ暗号化の設定
- 監査ログの実装
- フロントエンドのXSS/CSRF対策

## 監視・運用
- 分散トレーシングの設定
- メトリクス収集の実装
- アラート設定
- ログ集約の設定
- フロントエンドのエラー監視

## ライセンス
- Spring Boot: Apache License 2.0
- Spring Cloud: Apache License 2.0
- React: MIT License
- Next.js: MIT License
- DB2: IBM License Agreement
- AWS: AWS Service Terms "# transplant" 
