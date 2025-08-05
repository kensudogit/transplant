# AI Translator - 基幹システム設計書AI翻訳・実装ツール

## 概要

メインフレーム基幹システムの設計書をAIで解析し、オープン系環境（Spring Boot、React等）への実装を自動生成するツールです。

## 主な機能

- **設計書の自動解析**: 各種形式の設計書（Word、PDF、テキスト等）を自動解析
- **AI翻訳**: OpenAI GPT-4を使用した設計書の理解と翻訳
- **コード自動生成**: Spring Boot、React、TypeScriptの実装コードを自動生成
- **データベース設計**: エンティティとテーブル設計の自動生成
- **API設計**: RESTful APIエンドポイントの自動設計
- **フロントエンド実装**: Reactコンポーネントの自動生成

## 対応形式

### 入力形式
- Microsoft Word (.doc, .docx)
- PDF (.pdf)
- テキストファイル (.txt)
- Markdown (.md)

### 出力形式
- Java (Spring Boot)
- TypeScript
- React (TypeScript)
- OpenAPI仕様
- SQL DDL

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. OpenAI APIキーの設定

```bash
export OPENAI_API_KEY="your-api-key-here"
```

または、コマンドライン引数で指定：

```bash
python ai_translator.py --api-key "your-api-key-here" --design ./designs --output ./generated
```

## 使用方法

### 基本的な使用方法

```bash
python ai_translator.py --design ./design-documents --output ./generated-code
```

### 詳細オプション

```bash
python ai_translator.py \
  --design ./design-documents \
  --output ./generated-code \
  --config ./config.yaml \
  --api-key "your-api-key" \
  --verbose
```

### 設定ファイル例 (config.yaml)

```yaml
ai_model: "gpt-4"
max_tokens: 4000
temperature: 0.1
supported_formats:
  - ".doc"
  - ".docx"
  - ".pdf"
  - ".txt"
  - ".md"
output_formats:
  - "java"
  - "typescript"
  - "sql"
  - "yaml"
validation_enabled: true
```

## 出力構造

```
generated-code/
├── java/
│   ├── entities/
│   │   ├── PatientEntity.java
│   │   └── OrganEntity.java
│   ├── services/
│   │   ├── PatientService.java
│   │   └── OrganService.java
│   └── controllers/
│       ├── PatientController.java
│       └── OrganController.java
├── typescript/
│   └── interfaces/
│       ├── Patient.ts
│       └── Organ.ts
├── react/
│   └── components/
│       ├── PatientComponent.tsx
│       └── OrganComponent.tsx
├── api/
│   └── openapi.yaml
└── translation_report.json
```

## 翻訳プロセス

### 1. 設計書解析
- ドキュメント形式の自動判定
- 構造化データの抽出
- メタデータの解析

### 2. AI翻訳
- OpenAI GPT-4による設計書の理解
- オープン系実装への変換
- コード生成の指示

### 3. コード生成
- Spring Bootエンティティクラス
- サービスクラス
- コントローラークラス
- TypeScriptインターフェース
- Reactコンポーネント

### 4. 検証・レポート
- 生成コードの構文チェック
- 翻訳結果のレポート生成
- 改善提案の提示

## 翻訳マッピング

### COBOL → Java
| COBOL型 | Java型 |
|---------|--------|
| PIC X(10) | String |
| PIC 9(10) | Long |
| PIC 9(7)V99 | BigDecimal |
| COMP-3 | BigDecimal |
| COMP | Integer |

### DB2 → JPA
| DB2型 | JPA型 |
|-------|-------|
| VARCHAR | String |
| CHAR | String |
| INTEGER | Integer |
| DECIMAL | BigDecimal |
| TIMESTAMP | LocalDateTime |
| DATE | LocalDate |

## 制限事項

- OpenAI APIキーが必要
- 複雑な設計書は手動での調整が必要な場合があります
- 生成されたコードは基本的な実装のみで、ビジネスロジックは手動で追加する必要があります

## トラブルシューティング

### APIキーエラー
```
Error: No OpenAI API key provided
```
→ OpenAI APIキーを設定してください

### ファイル読み込みエラー
```
Error: Could not read file with any encoding
```
→ ファイルのエンコーディングを確認してください

### メモリ不足エラー
```
Error: File too large
```
→ 設定ファイルでmax_file_sizeを調整してください

## 開発者向け情報

### テスト実行
```bash
pytest tests/
```

### コードフォーマット
```bash
black ai_translator.py
```

### 型チェック
```bash
mypy ai_translator.py
```

## ライセンス

MIT License

## 貢献

プルリクエストやイシューの報告を歓迎します。 