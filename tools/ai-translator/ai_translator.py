#!/usr/bin/env python3
"""
AI Translator - 基幹システム設計書AI翻訳・実装ツール

メインフレーム基幹システムの設計書をAIで解析し、
オープン系環境（Spring Boot、React等）への実装を自動生成するツールです。

機能:
- 設計書の自動解析と構造化
- AIによる設計書の理解と翻訳
- オープン系実装コードの自動生成
- データベース設計の自動変換
- API設計の自動生成
- フロントエンド実装の自動生成
"""

import os
import sys
import re
import json
import logging
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, asdict
from datetime import datetime
import argparse
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.tree import Tree
import yaml
import pandas as pd
import openai
from openai import OpenAI
import requests
from jinja2 import Template, Environment, FileSystemLoader

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
console = Console()

@dataclass
class DesignDocument:
    """設計書の情報を格納するデータクラス"""
    name: str
    file_path: str
    document_type: str
    content: str
    structured_data: Dict[str, Any]
    metadata: Dict[str, Any]

@dataclass
class TranslationResult:
    """翻訳結果を格納するデータクラス"""
    original_document: DesignDocument
    translated_components: Dict[str, Any]
    generated_code: Dict[str, str]
    mapping_info: Dict[str, Any]
    validation_results: Dict[str, Any]

class AITranslator:
    """AI翻訳・実装生成クラス"""
    
    def __init__(self, config_path: Optional[str] = None, api_key: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.client = self._initialize_ai_client(api_key)
        self.design_docs: List[DesignDocument] = []
        self.translation_results: List[TranslationResult] = []
        
        # テンプレートエンジンの初期化
        self.template_env = Environment(
            loader=FileSystemLoader('templates'),
            trim_blocks=True,
            lstrip_blocks=True
        )
        
        # 翻訳マッピング
        self.translation_mappings = {
            'cobol_to_java': {
                'PIC X(10)': 'String',
                'PIC 9(10)': 'Long',
                'PIC 9(7)V99': 'BigDecimal',
                'PIC 9(8)': 'Integer',
                'PIC X(1)': 'String',
                'COMP-3': 'BigDecimal',
                'COMP': 'Integer'
            },
            'db2_to_jpa': {
                'VARCHAR': 'String',
                'CHAR': 'String',
                'INTEGER': 'Integer',
                'DECIMAL': 'BigDecimal',
                'TIMESTAMP': 'LocalDateTime',
                'DATE': 'LocalDate'
            }
        }
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """設定ファイルを読み込み"""
        default_config = {
            'ai_model': 'gpt-4',
            'max_tokens': 4000,
            'temperature': 0.1,
            'supported_formats': ['.doc', '.docx', '.pdf', '.txt', '.md'],
            'output_formats': ['java', 'typescript', 'sql', 'yaml'],
            'template_dir': 'templates',
            'output_dir': 'generated',
            'validation_enabled': True
        }
        
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                user_config = yaml.safe_load(f)
                default_config.update(user_config)
        
        return default_config
    
    def _initialize_ai_client(self, api_key: Optional[str]) -> Optional[OpenAI]:
        """AIクライアントを初期化"""
        if not api_key:
            api_key = os.getenv('OPENAI_API_KEY')
        
        if api_key:
            return OpenAI(api_key=api_key)
        else:
            console.print("[yellow]Warning: No OpenAI API key provided. Using mock responses.[/yellow]")
            return None
    
    def translate_design_to_implementation(self, design_dir: str, output_dir: str) -> None:
        """設計書を実装に翻訳"""
        design_path = Path(design_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        console.print(Panel.fit(
            "[bold blue]AI Design Translator[/bold blue]\n"
            "基幹システム設計書のAI翻訳・実装生成ツール",
            border_style="blue"
        ))
        
        # 設計書の読み込みと解析
        self._load_and_analyze_designs(design_path)
        
        # AI翻訳の実行
        self._perform_ai_translation()
        
        # 実装コードの生成
        self._generate_implementation_code(output_path)
        
        # 検証とレポート生成
        self._validate_and_report(output_path)
    
    def _load_and_analyze_designs(self, design_path: Path) -> None:
        """設計書を読み込み解析"""
        console.print("[bold cyan]Loading and analyzing design documents...[/bold cyan]")
        
        design_files = []
        for ext in self.config['supported_formats']:
            design_files.extend(design_path.rglob(f'*{ext}'))
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Processing design documents...", total=len(design_files))
            
            for file_path in design_files:
                try:
                    doc = self._parse_design_document(file_path)
                    if doc:
                        self.design_docs.append(doc)
                except Exception as e:
                    logger.error(f"Error analyzing design document {file_path}: {e}")
                
                progress.advance(task)
        
        console.print(f"[green]Loaded {len(self.design_docs)} design documents[/green]")
    
    def _parse_design_document(self, file_path: Path) -> Optional[DesignDocument]:
        """設計書を解析"""
        try:
            content = self._read_file(file_path)
            if not content:
                return None
            
            # ドキュメントタイプの判定
            doc_type = self._determine_document_type(file_path, content)
            
            # 構造化データの抽出
            structured_data = self._extract_structured_data(content, doc_type)
            
            # メタデータの抽出
            metadata = self._extract_metadata(file_path, content)
            
            return DesignDocument(
                name=file_path.stem,
                file_path=str(file_path),
                document_type=doc_type,
                content=content,
                structured_data=structured_data,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error parsing design document {file_path}: {e}")
            return None
    
    def _determine_document_type(self, file_path: Path, content: str) -> str:
        """ドキュメントタイプを判定"""
        filename = file_path.name.lower()
        content_lower = content.lower()
        
        if 'spec' in filename or '仕様' in filename:
            return 'specification'
        elif 'def' in filename or '定義' in filename:
            return 'definition'
        elif 'manual' in filename or 'マニュアル' in filename:
            return 'manual'
        elif 'design' in filename or '設計' in filename:
            return 'design'
        else:
            # コンテンツベースの判定
            if 'program' in content_lower or 'function' in content_lower:
                return 'specification'
            elif 'table' in content_lower or 'field' in content_lower:
                return 'definition'
            else:
                return 'general'
    
    def _extract_structured_data(self, content: str, doc_type: str) -> Dict[str, Any]:
        """構造化データを抽出"""
        structured_data = {
            'functions': [],
            'data_structures': [],
            'business_rules': [],
            'processes': [],
            'interfaces': []
        }
        
        if doc_type == 'specification':
            # 機能仕様の抽出
            structured_data['functions'] = self._extract_functions(content)
            structured_data['interfaces'] = self._extract_interfaces(content)
        
        elif doc_type == 'definition':
            # データ定義の抽出
            structured_data['data_structures'] = self._extract_data_structures(content)
        
        # ビジネスルールの抽出
        structured_data['business_rules'] = self._extract_business_rules(content)
        
        # プロセスの抽出
        structured_data['processes'] = self._extract_processes(content)
        
        return structured_data
    
    def _extract_functions(self, content: str) -> List[Dict[str, Any]]:
        """機能を抽出"""
        functions = []
        
        # 機能名のパターン
        patterns = [
            r'機能名[：:]\s*(\w+)',
            r'Function[:\s]*(\w+)',
            r'プログラム[：:]\s*(\w+)',
            r'Program[:\s]*(\w+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                functions.append({
                    'name': match,
                    'type': 'function',
                    'description': self._extract_function_description(content, match)
                })
        
        return functions
    
    def _extract_function_description(self, content: str, func_name: str) -> str:
        """機能の説明を抽出"""
        # 機能名の前後のテキストを取得
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if func_name in line:
                # 前後の行から説明を取得
                description_lines = []
                for j in range(max(0, i-2), min(len(lines), i+3)):
                    if j != i and lines[j].strip():
                        description_lines.append(lines[j].strip())
                return ' '.join(description_lines)
        
        return ""
    
    def _extract_data_structures(self, content: str) -> List[Dict[str, Any]]:
        """データ構造を抽出"""
        structures = []
        
        # データ構造のパターン
        patterns = [
            r'(\w+)\s*[：:]\s*(VARCHAR|CHAR|INTEGER|DECIMAL|DATE|TIMESTAMP)',
            r'項目名[：:]\s*(\w+)\s*型[：:]\s*(\w+)',
            r'Field[:\s]*(\w+)\s*Type[:\s]*(\w+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                if len(match) == 2:
                    structures.append({
                        'name': match[0],
                        'type': match[1],
                        'description': self._extract_field_description(content, match[0])
                    })
        
        return structures
    
    def _extract_field_description(self, content: str, field_name: str) -> str:
        """フィールドの説明を抽出"""
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if field_name in line:
                # 前後の行から説明を取得
                description_lines = []
                for j in range(max(0, i-1), min(len(lines), i+2)):
                    if j != i and lines[j].strip():
                        description_lines.append(lines[j].strip())
                return ' '.join(description_lines)
        
        return ""
    
    def _extract_business_rules(self, content: str) -> List[Dict[str, Any]]:
        """ビジネスルールを抽出"""
        rules = []
        
        # ビジネスルールのパターン
        patterns = [
            r'ルール[：:]\s*(.+)',
            r'Rule[:\s]*(.+)',
            r'条件[：:]\s*(.+)',
            r'Condition[:\s]*(.+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                rules.append({
                    'description': match.strip(),
                    'type': 'business_rule'
                })
        
        return rules
    
    def _extract_processes(self, content: str) -> List[Dict[str, Any]]:
        """プロセスを抽出"""
        processes = []
        
        # プロセスのパターン
        patterns = [
            r'プロセス[：:]\s*(.+)',
            r'Process[:\s]*(.+)',
            r'処理[：:]\s*(.+)',
            r'Step[:\s]*(.+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                processes.append({
                    'description': match.strip(),
                    'type': 'process'
                })
        
        return processes
    
    def _extract_interfaces(self, content: str) -> List[Dict[str, Any]]:
        """インターフェースを抽出"""
        interfaces = []
        
        # インターフェースのパターン
        patterns = [
            r'API[：:]\s*(.+)',
            r'インターフェース[：:]\s*(.+)',
            r'Interface[:\s]*(.+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                interfaces.append({
                    'description': match.strip(),
                    'type': 'interface'
                })
        
        return interfaces
    
    def _extract_metadata(self, file_path: Path, content: str) -> Dict[str, Any]:
        """メタデータを抽出"""
        metadata = {
            'version': '1.0',
            'last_updated': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
            'file_size': file_path.stat().st_size,
            'encoding': 'utf-8'
        }
        
        # バージョン情報の抽出
        version_patterns = [
            r'Version[:\s]*([\d\.]+)',
            r'Ver[.\s]*([\d\.]+)',
            r'v([\d\.]+)',
            r'バージョン[:\s]*([\d\.]+)'
        ]
        
        for pattern in version_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                metadata['version'] = match.group(1)
                break
        
        return metadata
    
    def _read_file(self, file_path: Path) -> Optional[str]:
        """ファイルを読み込み"""
        encodings = ['utf-8', 'shift_jis', 'cp932', 'cp037']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        
        logger.error(f"Could not read file with any encoding: {file_path}")
        return None
    
    def _perform_ai_translation(self) -> None:
        """AI翻訳を実行"""
        console.print("[bold cyan]Performing AI translation...[/bold cyan]")
        
        if not self.client:
            console.print("[yellow]Using mock AI translation (no API key)[/yellow]")
            self._perform_mock_translation()
            return
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Translating design documents...", total=len(self.design_docs))
            
            for doc in self.design_docs:
                try:
                    result = self._translate_single_document(doc)
                    if result:
                        self.translation_results.append(result)
                except Exception as e:
                    logger.error(f"Error translating document {doc.name}: {e}")
                
                progress.advance(task)
        
        console.print(f"[green]Translated {len(self.translation_results)} documents[/green]")
    
    def _translate_single_document(self, doc: DesignDocument) -> Optional[TranslationResult]:
        """単一ドキュメントを翻訳"""
        try:
            # AIプロンプトの構築
            prompt = self._build_translation_prompt(doc)
            
            # AI APIの呼び出し
            response = self.client.chat.completions.create(
                model=self.config['ai_model'],
                messages=[
                    {"role": "system", "content": "You are an expert system architect specializing in translating mainframe system designs to modern open system implementations."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config['max_tokens'],
                temperature=self.config['temperature']
            )
            
            # レスポンスの解析
            ai_response = response.choices[0].message.content
            translated_components = self._parse_ai_response(ai_response)
            
            return TranslationResult(
                original_document=doc,
                translated_components=translated_components,
                generated_code={},
                mapping_info={},
                validation_results={}
            )
            
        except Exception as e:
            logger.error(f"Error in AI translation: {e}")
            return None
    
    def _build_translation_prompt(self, doc: DesignDocument) -> str:
        """翻訳用プロンプトを構築"""
        prompt = f"""
以下の基幹システム設計書を解析し、オープン系環境（Spring Boot、React、TypeScript）への実装に翻訳してください。

ドキュメント名: {doc.name}
ドキュメントタイプ: {doc.document_type}

構造化データ:
{json.dumps(doc.structured_data, indent=2, ensure_ascii=False)}

要求事項:
1. Spring Boot エンティティクラスの生成
2. Spring Boot サービスクラスの生成
3. Spring Boot コントローラークラスの生成
4. TypeScript インターフェースの生成
5. React コンポーネントの生成
6. API エンドポイントの設計
7. データベース設計の提案

出力形式: JSON
"""
        return prompt
    
    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """AIレスポンスを解析"""
        try:
            # JSON部分を抽出
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                # 構造化されたテキストとして解析
                return self._parse_structured_response(response)
        except Exception as e:
            logger.error(f"Error parsing AI response: {e}")
            return {}
    
    def _parse_structured_response(self, response: str) -> Dict[str, Any]:
        """構造化されたレスポンスを解析"""
        result = {
            'entities': [],
            'services': [],
            'controllers': [],
            'interfaces': [],
            'components': [],
            'apis': []
        }
        
        # セクション別に解析
        sections = response.split('\n\n')
        for section in sections:
            if 'Entity:' in section or 'エンティティ:' in section:
                result['entities'].append(self._extract_entity_info(section))
            elif 'Service:' in section or 'サービス:' in section:
                result['services'].append(self._extract_service_info(section))
            elif 'Controller:' in section or 'コントローラー:' in section:
                result['controllers'].append(self._extract_controller_info(section))
        
        return result
    
    def _extract_entity_info(self, section: str) -> Dict[str, Any]:
        """エンティティ情報を抽出"""
        return {
            'name': self._extract_name(section),
            'fields': self._extract_fields(section),
            'annotations': self._extract_annotations(section)
        }
    
    def _extract_name(self, section: str) -> str:
        """名前を抽出"""
        name_match = re.search(r'Name[:\s]*(\w+)', section, re.IGNORECASE)
        if name_match:
            return name_match.group(1)
        return "Unknown"
    
    def _extract_fields(self, section: str) -> List[Dict[str, Any]]:
        """フィールドを抽出"""
        fields = []
        field_pattern = r'(\w+)\s*:\s*(\w+)(?:\s*//\s*(.+))?'
        matches = re.findall(field_pattern, section)
        
        for match in matches:
            fields.append({
                'name': match[0],
                'type': match[1],
                'description': match[2] if len(match) > 2 else ""
            })
        
        return fields
    
    def _extract_annotations(self, section: str) -> List[str]:
        """アノテーションを抽出"""
        annotations = []
        annotation_pattern = r'@(\w+)'
        matches = re.findall(annotation_pattern, section)
        
        for match in matches:
            annotations.append(f"@{match}")
        
        return annotations
    
    def _extract_service_info(self, section: str) -> Dict[str, Any]:
        """サービス情報を抽出"""
        return {
            'name': self._extract_name(section),
            'methods': self._extract_methods(section)
        }
    
    def _extract_controller_info(self, section: str) -> Dict[str, Any]:
        """コントローラー情報を抽出"""
        return {
            'name': self._extract_name(section),
            'endpoints': self._extract_endpoints(section)
        }
    
    def _extract_methods(self, section: str) -> List[Dict[str, Any]]:
        """メソッドを抽出"""
        methods = []
        method_pattern = r'(\w+)\s*\([^)]*\)\s*:\s*(\w+)'
        matches = re.findall(method_pattern, section)
        
        for match in matches:
            methods.append({
                'name': match[0],
                'return_type': match[1]
            })
        
        return methods
    
    def _extract_endpoints(self, section: str) -> List[Dict[str, Any]]:
        """エンドポイントを抽出"""
        endpoints = []
        endpoint_pattern = r'(\w+)\s+(\w+)\s+(\w+)'
        matches = re.findall(endpoint_pattern, section)
        
        for match in matches:
            endpoints.append({
                'method': match[0],
                'path': match[1],
                'handler': match[2]
            })
        
        return endpoints
    
    def _perform_mock_translation(self) -> None:
        """モック翻訳を実行（APIキーがない場合）"""
        for doc in self.design_docs:
            mock_result = self._create_mock_translation_result(doc)
            self.translation_results.append(mock_result)
    
    def _create_mock_translation_result(self, doc: DesignDocument) -> TranslationResult:
        """モック翻訳結果を作成"""
        # 基本的な翻訳結果を生成
        translated_components = {
            'entities': [],
            'services': [],
            'controllers': [],
            'interfaces': [],
            'components': [],
            'apis': []
        }
        
        # データ構造からエンティティを生成
        for data_struct in doc.structured_data.get('data_structures', []):
            entity = {
                'name': f"{data_struct['name'].title()}Entity",
                'fields': [
                    {
                        'name': data_struct['name'],
                        'type': self._map_cobol_to_java(data_struct['type']),
                        'description': data_struct.get('description', '')
                    }
                ],
                'annotations': ['@Entity', '@Table']
            }
            translated_components['entities'].append(entity)
        
        # 機能からサービスを生成
        for func in doc.structured_data.get('functions', []):
            service = {
                'name': f"{func['name'].title()}Service",
                'methods': [
                    {
                        'name': f"process{func['name'].title()}",
                        'return_type': 'void'
                    }
                ]
            }
            translated_components['services'].append(service)
        
        return TranslationResult(
            original_document=doc,
            translated_components=translated_components,
            generated_code={},
            mapping_info={},
            validation_results={}
        )
    
    def _map_cobol_to_java(self, cobol_type: str) -> str:
        """COBOL型をJava型にマッピング"""
        mapping = {
            'VARCHAR': 'String',
            'CHAR': 'String',
            'INTEGER': 'Integer',
            'DECIMAL': 'BigDecimal',
            'DATE': 'LocalDate',
            'TIMESTAMP': 'LocalDateTime'
        }
        
        return mapping.get(cobol_type.upper(), 'String')
    
    def _generate_implementation_code(self, output_path: Path) -> None:
        """実装コードを生成"""
        console.print("[bold cyan]Generating implementation code...[/bold cyan]")
        
        for result in self.translation_results:
            try:
                # Javaエンティティの生成
                self._generate_java_entities(result, output_path)
                
                # Javaサービスの生成
                self._generate_java_services(result, output_path)
                
                # Javaコントローラーの生成
                self._generate_java_controllers(result, output_path)
                
                # TypeScriptインターフェースの生成
                self._generate_typescript_interfaces(result, output_path)
                
                # Reactコンポーネントの生成
                self._generate_react_components(result, output_path)
                
                # API仕様の生成
                self._generate_api_specification(result, output_path)
                
            except Exception as e:
                logger.error(f"Error generating code for {result.original_document.name}: {e}")
    
    def _generate_java_entities(self, result: TranslationResult, output_path: Path) -> None:
        """Javaエンティティを生成"""
        entities_dir = output_path / 'java' / 'entities'
        entities_dir.mkdir(parents=True, exist_ok=True)
        
        for entity in result.translated_components.get('entities', []):
            entity_code = self._generate_entity_code(entity)
            
            entity_file = entities_dir / f"{entity['name']}.java"
            with open(entity_file, 'w', encoding='utf-8') as f:
                f.write(entity_code)
    
    def _generate_entity_code(self, entity: Dict[str, Any]) -> str:
        """エンティティコードを生成"""
        template = """
package com.transplant.entity;

import javax.persistence.*;
import java.time.LocalDateTime;
import java.math.BigDecimal;

@Entity
@Table(name = "{{ entity.name.upper() }}")
public class {{ entity.name }} {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    {% for field in entity.fields %}
    @Column(name = "{{ field.name.upper() }}")
    private {{ field.type }} {{ field.name }};
    
    {% endfor %}
    
    @Column(name = "CREATED_AT")
    private LocalDateTime createdAt;
    
    @Column(name = "UPDATED_AT")
    private LocalDateTime updatedAt;
    
    // Getters and Setters
    {% for field in entity.fields %}
    public {{ field.type }} get{{ field.name.title() }}() {
        return {{ field.name }};
    }
    
    public void set{{ field.name.title() }}({{ field.type }} {{ field.name }}) {
        this.{{ field.name }} = {{ field.name }};
    }
    
    {% endfor %}
    
    public Long getId() {
        return id;
    }
    
    public void setId(Long id) {
        this.id = id;
    }
    
    public LocalDateTime getCreatedAt() {
        return createdAt;
    }
    
    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }
    
    public LocalDateTime getUpdatedAt() {
        return updatedAt;
    }
    
    public void setUpdatedAt(LocalDateTime updatedAt) {
        this.updatedAt = updatedAt;
    }
}
"""
        
        template_obj = Template(template)
        return template_obj.render(entity=entity)
    
    def _generate_java_services(self, result: TranslationResult, output_path: Path) -> None:
        """Javaサービスを生成"""
        services_dir = output_path / 'java' / 'services'
        services_dir.mkdir(parents=True, exist_ok=True)
        
        for service in result.translated_components.get('services', []):
            service_code = self._generate_service_code(service)
            
            service_file = services_dir / f"{service['name']}.java"
            with open(service_file, 'w', encoding='utf-8') as f:
                f.write(service_code)
    
    def _generate_service_code(self, service: Dict[str, Any]) -> str:
        """サービスコードを生成"""
        template = """
package com.transplant.service;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import lombok.RequiredArgsConstructor;

@Service
@RequiredArgsConstructor
@Transactional
public class {{ service.name }} {
    
    {% for method in service.methods %}
    public {{ method.return_type }} {{ method.name }}() {
        // TODO: Implement business logic
        throw new UnsupportedOperationException("Not implemented yet");
    }
    
    {% endfor %}
}
"""
        
        template_obj = Template(template)
        return template_obj.render(service=service)
    
    def _generate_java_controllers(self, result: TranslationResult, output_path: Path) -> None:
        """Javaコントローラーを生成"""
        controllers_dir = output_path / 'java' / 'controllers'
        controllers_dir.mkdir(parents=True, exist_ok=True)
        
        for controller in result.translated_components.get('controllers', []):
            controller_code = self._generate_controller_code(controller)
            
            controller_file = controllers_dir / f"{controller['name']}.java"
            with open(controller_file, 'w', encoding='utf-8') as f:
                f.write(controller_code)
    
    def _generate_controller_code(self, controller: Dict[str, Any]) -> str:
        """コントローラーコードを生成"""
        template = """
package com.transplant.controller;

import org.springframework.web.bind.annotation.*;
import lombok.RequiredArgsConstructor;

@RestController
@RequestMapping("/api/{{ controller.name.lower() }}")
@RequiredArgsConstructor
public class {{ controller.name }} {
    
    {% for endpoint in controller.endpoints %}
    @{{ endpoint.method.title() }}Mapping("{{ endpoint.path }}")
    public ResponseEntity<?> {{ endpoint.handler }}() {
        // TODO: Implement endpoint logic
        return ResponseEntity.ok().build();
    }
    
    {% endfor %}
}
"""
        
        template_obj = Template(template)
        return template_obj.render(controller=controller)
    
    def _generate_typescript_interfaces(self, result: TranslationResult, output_path: Path) -> None:
        """TypeScriptインターフェースを生成"""
        interfaces_dir = output_path / 'typescript' / 'interfaces'
        interfaces_dir.mkdir(parents=True, exist_ok=True)
        
        for entity in result.translated_components.get('entities', []):
            interface_code = self._generate_interface_code(entity)
            
            interface_file = interfaces_dir / f"{entity['name']}.ts"
            with open(interface_file, 'w', encoding='utf-8') as f:
                f.write(interface_code)
    
    def _generate_interface_code(self, entity: Dict[str, Any]) -> str:
        """インターフェースコードを生成"""
        template = """
export interface {{ entity.name }} {
    id?: number;
    {% for field in entity.fields %}
    {{ field.name }}: {{ field.type.lower() }};
    {% endfor %}
    createdAt?: string;
    updatedAt?: string;
}
"""
        
        template_obj = Template(template)
        return template_obj.render(entity=entity)
    
    def _generate_react_components(self, result: TranslationResult, output_path: Path) -> None:
        """Reactコンポーネントを生成"""
        components_dir = output_path / 'react' / 'components'
        components_dir.mkdir(parents=True, exist_ok=True)
        
        for entity in result.translated_components.get('entities', []):
            component_code = self._generate_react_component_code(entity)
            
            component_file = components_dir / f"{entity['name']}Component.tsx"
            with open(component_file, 'w', encoding='utf-8') as f:
                f.write(component_code)
    
    def _generate_react_component_code(self, entity: Dict[str, Any]) -> str:
        """Reactコンポーネントコードを生成"""
        template = """
import React, { useState, useEffect } from 'react';
import { {{ entity.name }} } from '../interfaces/{{ entity.name }}';

interface {{ entity.name }}ComponentProps {
    data?: {{ entity.name }};
    onSave?: (data: {{ entity.name }}) => void;
}

export const {{ entity.name }}Component: React.FC<{{ entity.name }}ComponentProps> = ({ data, onSave }) => {
    const [formData, setFormData] = useState<{{ entity.name }}>(data || {});
    
    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (onSave) {
            onSave(formData);
        }
    };
    
    return (
        <form onSubmit={handleSubmit}>
            <h2>{{ entity.name }}</h2>
            {% for field in entity.fields %}
            <div>
                <label htmlFor="{{ field.name }}">{{ field.name }}:</label>
                <input
                    type="text"
                    id="{{ field.name }}"
                    value={formData.{{ field.name }} || ''}
                    onChange={(e) => setFormData({...formData, {{ field.name }}: e.target.value})}
                />
            </div>
            {% endfor %}
            <button type="submit">Save</button>
        </form>
    );
};
"""
        
        template_obj = Template(template)
        return template_obj.render(entity=entity)
    
    def _generate_api_specification(self, result: TranslationResult, output_path: Path) -> None:
        """API仕様を生成"""
        api_dir = output_path / 'api'
        api_dir.mkdir(parents=True, exist_ok=True)
        
        api_spec = self._generate_openapi_specification(result)
        
        api_file = api_dir / 'openapi.yaml'
        with open(api_file, 'w', encoding='utf-8') as f:
            f.write(api_spec)
    
    def _generate_openapi_specification(self, result: TranslationResult) -> str:
        """OpenAPI仕様を生成"""
        template = """
openapi: 3.0.0
info:
  title: {{ result.original_document.name }} API
  version: 1.0.0
  description: Generated from design document

paths:
  {% for controller in result.translated_components.controllers %}
  {% for endpoint in controller.endpoints %}
  /api/{{ controller.name.lower() }}{{ endpoint.path }}:
    {{ endpoint.method.lower() }}:
      summary: {{ endpoint.handler }}
      responses:
        '200':
          description: Success
        '400':
          description: Bad Request
        '500':
          description: Internal Server Error
  {% endfor %}
  {% endfor %}

components:
  schemas:
    {% for entity in result.translated_components.entities %}
    {{ entity.name }}:
      type: object
      properties:
        id:
          type: integer
        {% for field in entity.fields %}
        {{ field.name }}:
          type: {{ field.type.lower() }}
        {% endfor %}
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
    {% endfor %}
"""
        
        template_obj = Template(template)
        return template_obj.render(result=result)
    
    def _validate_and_report(self, output_path: Path) -> None:
        """検証とレポート生成"""
        console.print("[bold cyan]Validating and generating reports...[/bold cyan]")
        
        # 検証結果の生成
        validation_results = self._validate_generated_code(output_path)
        
        # レポートの生成
        self._generate_translation_report(output_path, validation_results)
        
        console.print(f"[green]Translation completed! Output directory: {output_path}[/green]")
    
    def _validate_generated_code(self, output_path: Path) -> Dict[str, Any]:
        """生成されたコードを検証"""
        validation_results = {
            'total_files': 0,
            'valid_files': 0,
            'errors': [],
            'warnings': []
        }
        
        # ファイル数のカウント
        for file_path in output_path.rglob('*'):
            if file_path.is_file():
                validation_results['total_files'] += 1
                
                # 基本的な構文チェック
                if self._validate_file_syntax(file_path):
                    validation_results['valid_files'] += 1
                else:
                    validation_results['errors'].append(str(file_path))
        
        return validation_results
    
    def _validate_file_syntax(self, file_path: Path) -> bool:
        """ファイルの構文を検証"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 基本的な構文チェック
            if file_path.suffix == '.java':
                return self._validate_java_syntax(content)
            elif file_path.suffix == '.ts' or file_path.suffix == '.tsx':
                return self._validate_typescript_syntax(content)
            else:
                return True
        except Exception:
            return False
    
    def _validate_java_syntax(self, content: str) -> bool:
        """Java構文を検証"""
        # 基本的な構文チェック
        required_elements = ['class', '{', '}']
        return all(element in content for element in required_elements)
    
    def _validate_typescript_syntax(self, content: str) -> bool:
        """TypeScript構文を検証"""
        # 基本的な構文チェック
        required_elements = ['interface', '{', '}']
        return all(element in content for element in required_elements)
    
    def _generate_translation_report(self, output_path: Path, validation_results: Dict[str, Any]) -> None:
        """翻訳レポートを生成"""
        report_data = {
            'translation_summary': {
                'total_documents': len(self.design_docs),
                'translated_documents': len(self.translation_results),
                'generated_files': validation_results['total_files'],
                'valid_files': validation_results['valid_files']
            },
            'validation_results': validation_results,
            'translation_details': [
                {
                    'original_document': result.original_document.name,
                    'translated_components': len(result.translated_components.get('entities', [])),
                    'generated_services': len(result.translated_components.get('services', [])),
                    'generated_controllers': len(result.translated_components.get('controllers', []))
                }
                for result in self.translation_results
            ]
        }
        
        # JSONレポート
        report_file = output_path / 'translation_report.json'
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        # サマリーテーブルの表示
        table = Table(title="Translation Summary")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="magenta")
        
        table.add_row("Total Documents", str(report_data['translation_summary']['total_documents']))
        table.add_row("Translated Documents", str(report_data['translation_summary']['translated_documents']))
        table.add_row("Generated Files", str(report_data['translation_summary']['generated_files']))
        table.add_row("Valid Files", str(report_data['translation_summary']['valid_files']))
        
        console.print(table)

def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='AI Design Translator')
    parser.add_argument('--design', required=True, help='Directory containing design documents')
    parser.add_argument('--output', required=True, help='Output directory for generated code')
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--api-key', help='OpenAI API key')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        translator = AITranslator(args.config, args.api_key)
        translator.translate_design_to_implementation(args.design, args.output)
        
        console.print(f"\n[bold green]Translation completed![/bold green]")
        console.print(f"Generated code available in: {args.output}")
        
    except Exception as e:
        console.print(f"[bold red]Error: {e}[/bold red]")
        sys.exit(1)

if __name__ == '__main__':
    main() 