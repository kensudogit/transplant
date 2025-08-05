# RPG to Java Converter - IBM AS400 RPGプログラム変換ツール

## 概要

IBM AS400上で稼働しているRPGプログラム（RPG/400、RPG III、RPG/ILE）をJavaソースコードに変換するツールです。

## 対応形式

### 入力形式
- **RPG/400** (Fixed Format)
- **RPG III** (Fixed Format)
- **RPG/ILE** (Free Format)
- **RPG/ILE** (Fixed Format)

### 出力形式
- **Java** (Spring Boot)
- **JPA Entity**
- **Service Layer**
- **Controller Layer**
- **Repository Layer**

## 主な機能

- **RPGプログラム解析**: 各種RPG形式の自動解析
- **データ型変換**: RPGデータ型からJavaデータ型への自動変換
- **ファイル仕様変換**: RPGファイル仕様からJPAエンティティへの変換
- **計算仕様変換**: RPG計算仕様からJavaメソッドへの変換
- **出力仕様変換**: RPG出力仕様からREST APIへの変換
- **コード生成**: Spring Bootアプリケーションの自動生成

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. 設定ファイルの作成（オプション）

```yaml
# config.yaml
input_extensions:
  - ".rpg"
  - ".rpgle"
  - ".rpgle400"

output_package: "com.transplant"
generate_entities: true
generate_services: true
generate_controllers: true
generate_repositories: true
use_lombok: true
use_validation: true
use_swagger: true
```

## 使用方法

### 基本的な使用方法

```bash
python rpg_converter.py --input ./rpg-programs --output ./java-code
```

### 詳細オプション

```bash
python rpg_converter.py \
  --input ./rpg-programs \
  --output ./java-code \
  --config ./config.yaml \
  --verbose
```

## 変換マッピング

### RPGデータ型 → Javaデータ型

| RPG型 | 説明 | Java型 |
|-------|------|--------|
| A | Character | String |
| N | Numeric | Integer |
| P | Packed Decimal | BigDecimal |
| Z | Zoned Decimal | BigDecimal |
| S | Signed Integer | Integer |
| F | Float | Float |
| D | Date | LocalDate |
| T | Time | LocalTime |
| L | Timestamp | LocalDateTime |

### RPGファイルタイプ → Java用途

| RPGファイルタイプ | 説明 | Java用途 |
|------------------|------|----------|
| DISK | データベースファイル | JPA Entity |
| PRINTER | プリンターファイル | Output Service |
| WORKSTN | ワークステーションファイル | Display Service |
| SPECIAL | 特殊ファイル | Special Service |

### RPG仕様 → Java構造

| RPG仕様 | Java構造 |
|---------|----------|
| File Specification (F-spec) | JPA Entity |
| Input Specification (I-spec) | DTO/Request |
| Calculation Specification (C-spec) | Service Method |
| Output Specification (O-spec) | Controller Endpoint |

## 出力構造

```
java-code/
├── java/
│   ├── entities/
│   │   ├── CustomerEntity.java
│   │   └── OrderEntity.java
│   ├── services/
│   │   ├── CustomerService.java
│   │   └── OrderService.java
│   ├── controllers/
│   │   ├── CustomerController.java
│   │   └── OrderController.java
│   └── repositories/
│       ├── CustomerRepository.java
│       └── OrderRepository.java
├── templates/
│   ├── entity.java.j2
│   ├── service.java.j2
│   ├── controller.java.j2
│   └── repository.java.j2
└── conversion_report.json
```

## 変換プロセス

### 1. RPGプログラム解析
- ファイル形式の自動判定（Fixed/Free Format）
- RPGバージョンの自動判定
- 仕様書の解析（F-spec、I-spec、C-spec、O-spec）

### 2. データ構造変換
- RPGフィールド定義の解析
- データ型のマッピング
- 制約条件の変換

### 3. ビジネスロジック変換
- 計算仕様の解析
- 条件分岐の変換
- ループ処理の変換

### 4. Javaコード生成
- JPAエンティティの生成
- サービスクラスの生成
- コントローラークラスの生成
- リポジトリクラスの生成

## 変換例

### RPG/400 Fixed Format 入力例

```
     H
     FCUSTOMER  UF   E           K DISK
     I        DS
     I         1  10CUSTID
     I        11  30CUSTNAME
     I        31  50CUSTADDR
     C     *ENTRY        PLIST
     C                   PARM                    CUSTID
     C     CUSTID        CHAIN     CUSTOMER
     C                   IF        %FOUND
     C                   EVAL      CUSTNAME = CUSTNAME
     C                   EVAL      CUSTADDR = CUSTADDR
     C                   ENDIF
     C                   SETON                                        LR
```

### 生成されるJavaコード

#### CustomerEntity.java
```java
@Entity
@Table(name = "CUSTOMER")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class CustomerEntity {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(name = "CUSTID", length = 10)
    private String custId;
    
    @Column(name = "CUSTNAME", length = 20)
    private String custName;
    
    @Column(name = "CUSTADDR", length = 20)
    private String custAddr;
    
    @Column(name = "CREATED_AT")
    private LocalDateTime createdAt;
    
    @Column(name = "UPDATED_AT")
    private LocalDateTime updatedAt;
}
```

#### CustomerService.java
```java
@Service
@RequiredArgsConstructor
@Slf4j
@Transactional
public class CustomerService {
    
    private final CustomerRepository customerRepository;
    
    @Transactional(readOnly = true)
    public Optional<CustomerEntity> findById(String custId) {
        log.info("Finding customer by id: {}", custId);
        return customerRepository.findByCustId(custId);
    }
    
    public CustomerEntity save(CustomerEntity customer) {
        log.info("Saving customer: {}", customer);
        return customerRepository.save(customer);
    }
}
```

#### CustomerController.java
```java
@RestController
@RequestMapping("/api/customers")
@RequiredArgsConstructor
@Slf4j
public class CustomerController {
    
    private final CustomerService customerService;
    
    @GetMapping("/{custId}")
    public ResponseEntity<CustomerEntity> getById(@PathVariable String custId) {
        log.info("Getting customer by id: {}", custId);
        Optional<CustomerEntity> customer = customerService.findById(custId);
        return customer.map(ResponseEntity::ok)
                      .orElse(ResponseEntity.notFound().build());
    }
    
    @PostMapping
    public ResponseEntity<CustomerEntity> create(@Valid @RequestBody CustomerEntity customer) {
        log.info("Creating new customer: {}", customer);
        CustomerEntity createdCustomer = customerService.save(customer);
        return ResponseEntity.ok(createdCustomer);
    }
}
```

## 制限事項

- 複雑なRPGロジックは手動での調整が必要な場合があります
- 一部のRPG固有機能（インジケーター、外部記述等）は完全に変換できない場合があります
- 生成されたコードは基本的な実装のみで、ビジネスロジックは手動で追加する必要があります

## トラブルシューティング

### ファイル読み込みエラー
```
Error: Could not read file with any encoding
```
→ RPGファイルのエンコーディングを確認してください（通常はEBCDIC）

### 解析エラー
```
Error: Error parsing RPG program
```
→ RPGプログラムの構文を確認してください

### 変換エラー
```
Error: Error generating Java code
```
→ 設定ファイルとテンプレートを確認してください

## 開発者向け情報

### テスト実行
```bash
pytest tests/
```

### コードフォーマット
```bash
black rpg_converter.py
```

### 型チェック
```bash
mypy rpg_converter.py
```

## ライセンス

MIT License

## 貢献

プルリクエストやイシューの報告を歓迎します。 