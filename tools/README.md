# メインフレーム移植ツール群

## 概要
IBMメインフレーム（汎用機）で開発・運用されている基幹システム（COBOL、JCL、コピー句等）をオープン系環境に移植する際に必要なツール群です。

## ツール構成

### 1. ソースコード解析・変換ツール
- **COBOL Parser**: COBOLソースコードの構文解析
- **JCL Converter**: JCLからシェルスクリプトへの変換
- **Copy Book Analyzer**: コピー句の構造解析
- **Data Mapping Tool**: データ構造のマッピング支援

### 2. データベース移行ツール
- **DB2 Migration Tool**: DB2 for z/OSからオープン系DB2への移行
- **Data Extraction Tool**: メインフレームデータの抽出
- **Schema Converter**: スキーマ定義の変換
- **Data Validation Tool**: 移行データの整合性チェック

### 3. テスト・品質管理ツール
- **Test Data Generator**: テストデータ生成
- **Regression Testing Tool**: 回帰テスト自動化
- **Performance Testing Tool**: パフォーマンステスト
- **Code Quality Analyzer**: コード品質分析

### 4. プロジェクト管理ツール
- **Migration Tracker**: 移植進捗管理
- **Issue Tracker**: 課題管理
- **Documentation Generator**: ドキュメント自動生成
- **Progress Reporter**: 進捗レポート生成

## ディレクトリ構成
```
tools/
├── cobol-parser/           # COBOL解析ツール
├── jcl-converter/          # JCL変換ツール
├── copybook-analyzer/      # コピー句解析ツール
├── data-mapper/            # データマッピングツール
├── db-migration/           # データベース移行ツール
├── test-tools/             # テストツール群
├── quality-tools/          # 品質管理ツール
├── project-management/     # プロジェクト管理ツール
├── documentation/          # ドキュメント生成ツール
└── scripts/                # 共通スクリプト
```

## 使用方法

### 1. 環境セットアップ
```bash
cd tools
./setup.sh
```

### 2. COBOL解析
```bash
cd cobol-parser
python analyze_cobol.py --source ../src/cobol --output ../analysis
```

### 3. JCL変換
```bash
cd jcl-converter
python convert_jcl.py --input ../src/jcl --output ../converted
```

### 4. データベース移行
```bash
cd db-migration
python migrate_db.py --source mainframe --target open
```

## ライセンス
- 各ツールのライセンスは個別のディレクトリ内のLICENSEファイルを参照
- 商用利用の場合は別途ライセンス契約が必要 