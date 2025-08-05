#!/usr/bin/env python3
"""
Design Validator - 基幹システム設計書・定義書と実装の相違検出ツール

メインフレーム基幹システムにおいて、設計書・定義書と実装の相違を
自動的に検出し、改善提案を行うツールです。

機能:
- 設計書と実装の自動比較
- 相違箇所の特定と分類
- 影響度分析
- 改善提案の生成
- 検証レポートの出力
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
from difflib import SequenceMatcher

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
    document_type: str  # 'spec', 'definition', 'manual'
    version: str
    last_updated: str
    content_hash: str
    sections: List[Dict[str, Any]]

@dataclass
class Implementation:
    """実装の情報を格納するデータクラス"""
    name: str
    file_path: str
    implementation_type: str  # 'cobol', 'jcl', 'copybook'
    content_hash: str
    functions: List[Dict[str, Any]]
    data_structures: List[Dict[str, Any]]

@dataclass
class Discrepancy:
    """相違箇所の情報を格納するデータクラス"""
    id: str
    type: str  # 'missing', 'extra', 'different', 'deprecated'
    severity: str  # 'critical', 'high', 'medium', 'low'
    description: str
    design_reference: str
    implementation_reference: str
    impact_analysis: Dict[str, Any]
    suggested_action: str
    estimated_effort: str

class DesignValidator:
    """設計書と実装の相違検出クラス"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.design_docs: List[DesignDocument] = []
        self.implementations: List[Implementation] = []
        self.discrepancies: List[Discrepancy] = []
        
        # 検出パターン
        self.patterns = {
            'function_name': r'PROGRAM-ID\.\s+(\w+)',
            'data_structure': r'^\s*(\d{2})\s+(\w+)\s+(.+?)(?:\.|$)',
            'jcl_job': r'^//\s*(\w+)\s+JOB\s+(.+)$',
            'copy_statement': r'COPY\s+(\w+)',
            'sql_statement': r'EXEC\s+SQL\s+(.+?)\s+END-EXEC',
            'table_definition': r'CREATE\s+TABLE\s+(\w+)',
            'field_definition': r'(\w+)\s+(VARCHAR|CHAR|INTEGER|DECIMAL)'
        }
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """設定ファイルを読み込み"""
        default_config = {
            'design_extensions': ['.doc', '.docx', '.pdf', '.txt', '.md'],
            'implementation_extensions': ['.cbl', '.cob', '.cpy', '.jcl', '.sql'],
            'severity_thresholds': {
                'critical': 0.9,
                'high': 0.7,
                'medium': 0.5,
                'low': 0.3
            },
            'similarity_threshold': 0.8,
            'max_file_size': 50 * 1024 * 1024  # 50MB
        }
        
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                user_config = yaml.safe_load(f)
                default_config.update(user_config)
        
        return default_config
    
    def validate_design_implementation(self, design_dir: str, implementation_dir: str, output_dir: str) -> None:
        """設計書と実装の相違を検証"""
        design_path = Path(design_dir)
        implementation_path = Path(implementation_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        console.print(Panel.fit(
            "[bold blue]Design-Implementation Validator[/bold blue]\n"
            "基幹システム設計書・定義書と実装の相違検出ツール",
            border_style="blue"
        ))
        
        # 設計書の解析
        self._analyze_design_documents(design_path)
        
        # 実装の解析
        self._analyze_implementations(implementation_path)
        
        # 相違の検出
        self._detect_discrepancies()
        
        # 影響度分析
        self._analyze_impact()
        
        # 改善提案の生成
        self._generate_improvement_suggestions()
        
        # レポートの出力
        self._generate_reports(output_path)
    
    def _analyze_design_documents(self, design_path: Path) -> None:
        """設計書を解析"""
        console.print("[bold cyan]Analyzing design documents...[/bold cyan]")
        
        design_files = []
        for ext in self.config['design_extensions']:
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
        
        console.print(f"[green]Analyzed {len(self.design_docs)} design documents[/green]")
    
    def _parse_design_document(self, file_path: Path) -> Optional[DesignDocument]:
        """設計書を解析"""
        try:
            if file_path.stat().st_size > self.config['max_file_size']:
                logger.warning(f"Design document too large: {file_path}")
                return None
            
            content = self._read_file(file_path)
            if not content:
                return None
            
            # ファイルタイプの判定
            doc_type = self._determine_document_type(file_path, content)
            
            # バージョン情報の抽出
            version = self._extract_version(content)
            
            # 最終更新日の抽出
            last_updated = self._extract_last_updated(file_path, content)
            
            # コンテンツハッシュの計算
            content_hash = hashlib.md5(content.encode()).hexdigest()
            
            # セクションの解析
            sections = self._parse_document_sections(content)
            
            return DesignDocument(
                name=file_path.stem,
                file_path=str(file_path),
                document_type=doc_type,
                version=version,
                last_updated=last_updated,
                content_hash=content_hash,
                sections=sections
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
    
    def _extract_version(self, content: str) -> str:
        """バージョン情報を抽出"""
        version_patterns = [
            r'Version[:\s]*([\d\.]+)',
            r'Ver[.\s]*([\d\.]+)',
            r'v([\d\.]+)',
            r'バージョン[:\s]*([\d\.]+)'
        ]
        
        for pattern in version_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return '1.0'
    
    def _extract_last_updated(self, file_path: Path, content: str) -> str:
        """最終更新日を抽出"""
        # ファイルの更新日時を取得
        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
        
        # コンテンツ内の日付を検索
        date_patterns = [
            r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})',
            r'(\d{1,2}[-/]\d{1,2}[-/]\d{4})',
            r'Updated[:\s]*(\d{4}[-/]\d{1,2}[-/]\d{1,2})',
            r'更新日[:\s]*(\d{4}[-/]\d{1,2}[-/]\d{1,2})'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, content)
            if match:
                try:
                    return datetime.strptime(match.group(1), '%Y-%m-%d').isoformat()
                except ValueError:
                    continue
        
        return mtime.isoformat()
    
    def _parse_document_sections(self, content: str) -> List[Dict[str, Any]]:
        """ドキュメントセクションを解析"""
        sections = []
        lines = content.split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            
            # セクションタイトルの検出
            if re.match(r'^[0-9]+\..*', line) or re.match(r'^[A-Z][A-Z\s]+$', line):
                if current_section:
                    sections.append(current_section)
                
                current_section = {
                    'title': line,
                    'content': [],
                    'functions': [],
                    'data_structures': []
                }
            
            elif current_section:
                current_section['content'].append(line)
                
                # 関数名の検出
                func_match = re.search(self.patterns['function_name'], line, re.IGNORECASE)
                if func_match:
                    current_section['functions'].append(func_match.group(1))
                
                # データ構造の検出
                data_match = re.search(self.patterns['data_structure'], line)
                if data_match:
                    current_section['data_structures'].append({
                        'level': data_match.group(1),
                        'name': data_match.group(2),
                        'definition': data_match.group(3)
                    })
        
        # 最後のセクションを追加
        if current_section:
            sections.append(current_section)
        
        return sections
    
    def _analyze_implementations(self, implementation_path: Path) -> None:
        """実装を解析"""
        console.print("[bold cyan]Analyzing implementations...[/bold cyan]")
        
        impl_files = []
        for ext in self.config['implementation_extensions']:
            impl_files.extend(implementation_path.rglob(f'*{ext}'))
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Processing implementations...", total=len(impl_files))
            
            for file_path in impl_files:
                try:
                    impl = self._parse_implementation(file_path)
                    if impl:
                        self.implementations.append(impl)
                except Exception as e:
                    logger.error(f"Error analyzing implementation {file_path}: {e}")
                
                progress.advance(task)
        
        console.print(f"[green]Analyzed {len(self.implementations)} implementations[/green]")
    
    def _parse_implementation(self, file_path: Path) -> Optional[Implementation]:
        """実装を解析"""
        try:
            if file_path.stat().st_size > self.config['max_file_size']:
                logger.warning(f"Implementation file too large: {file_path}")
                return None
            
            content = self._read_file(file_path)
            if not content:
                return None
            
            # 実装タイプの判定
            impl_type = self._determine_implementation_type(file_path, content)
            
            # コンテンツハッシュの計算
            content_hash = hashlib.md5(content.encode()).hexdigest()
            
            # 関数の抽出
            functions = self._extract_functions(content, impl_type)
            
            # データ構造の抽出
            data_structures = self._extract_data_structures(content, impl_type)
            
            return Implementation(
                name=file_path.stem,
                file_path=str(file_path),
                implementation_type=impl_type,
                content_hash=content_hash,
                functions=functions,
                data_structures=data_structures
            )
            
        except Exception as e:
            logger.error(f"Error parsing implementation {file_path}: {e}")
            return None
    
    def _determine_implementation_type(self, file_path: Path, content: str) -> str:
        """実装タイプを判定"""
        ext = file_path.suffix.lower()
        
        if ext in ['.cbl', '.cob']:
            return 'cobol'
        elif ext == '.cpy':
            return 'copybook'
        elif ext == '.jcl':
            return 'jcl'
        elif ext == '.sql':
            return 'sql'
        else:
            # コンテンツベースの判定
            content_lower = content.lower()
            if 'program-id' in content_lower:
                return 'cobol'
            elif 'copy' in content_lower:
                return 'copybook'
            elif '//' in content_lower and 'job' in content_lower:
                return 'jcl'
            else:
                return 'unknown'
    
    def _extract_functions(self, content: str, impl_type: str) -> List[Dict[str, Any]]:
        """関数を抽出"""
        functions = []
        
        if impl_type == 'cobol':
            # COBOLプログラムの関数を抽出
            func_matches = re.findall(self.patterns['function_name'], content, re.IGNORECASE)
            for func_name in func_matches:
                functions.append({
                    'name': func_name,
                    'type': 'program',
                    'language': 'cobol'
                })
        
        elif impl_type == 'sql':
            # SQLの関数を抽出
            sql_matches = re.findall(r'CREATE\s+(FUNCTION|PROCEDURE)\s+(\w+)', content, re.IGNORECASE)
            for sql_type, func_name in sql_matches:
                functions.append({
                    'name': func_name,
                    'type': sql_type.lower(),
                    'language': 'sql'
                })
        
        return functions
    
    def _extract_data_structures(self, content: str, impl_type: str) -> List[Dict[str, Any]]:
        """データ構造を抽出"""
        structures = []
        
        if impl_type in ['cobol', 'copybook']:
            # COBOLデータ構造を抽出
            data_matches = re.findall(self.patterns['data_structure'], content, re.MULTILINE)
            for level, name, definition in data_matches:
                structures.append({
                    'level': level,
                    'name': name,
                    'definition': definition,
                    'type': 'cobol_field'
                })
        
        elif impl_type == 'sql':
            # SQLテーブル定義を抽出
            table_matches = re.findall(self.patterns['table_definition'], content, re.IGNORECASE)
            for table_name in table_matches:
                structures.append({
                    'name': table_name,
                    'type': 'sql_table'
                })
        
        return structures
    
    def _read_file(self, file_path: Path) -> Optional[str]:
        """ファイルを読み込み（エンコーディング自動判定）"""
        encodings = ['utf-8', 'shift_jis', 'cp932', 'cp037']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        
        logger.error(f"Could not read file with any encoding: {file_path}")
        return None
    
    def _detect_discrepancies(self) -> None:
        """相違を検出"""
        console.print("[bold cyan]Detecting discrepancies...[/bold cyan]")
        
        discrepancy_id = 1
        
        # 設計書に記載されているが実装にないもの
        for doc in self.design_docs:
            for section in doc.sections:
                for func in section.get('functions', []):
                    if not self._find_implementation_function(func):
                        self.discrepancies.append(Discrepancy(
                            id=f"DISC-{discrepancy_id:04d}",
                            type='missing',
                            severity='high',
                            description=f"Function '{func}' is documented but not implemented",
                            design_reference=f"{doc.name}: {section['title']}",
                            implementation_reference="Not found",
                            impact_analysis=self._analyze_function_impact(func),
                            suggested_action="Implement the missing function or update documentation",
                            estimated_effort="2-5 days"
                        ))
                        discrepancy_id += 1
        
        # 実装にあるが設計書に記載されていないもの
        for impl in self.implementations:
            for func in impl.functions:
                if not self._find_design_function(func['name']):
                    self.discrepancies.append(Discrepancy(
                        id=f"DISC-{discrepancy_id:04d}",
                        type='extra',
                        severity='medium',
                        description=f"Function '{func['name']}' is implemented but not documented",
                        design_reference="Not documented",
                        implementation_reference=f"{impl.name}: {func['name']}",
                        impact_analysis=self._analyze_function_impact(func['name']),
                        suggested_action="Add documentation or remove unused implementation",
                        estimated_effort="1-2 days"
                    ))
                    discrepancy_id += 1
        
        # データ構造の相違
        for doc in self.design_docs:
            for section in doc.sections:
                for data_struct in section.get('data_structures', []):
                    impl_struct = self._find_implementation_data_structure(data_struct['name'])
                    if impl_struct:
                        similarity = self._calculate_similarity(data_struct, impl_struct)
                        if similarity < self.config['similarity_threshold']:
                            self.discrepancies.append(Discrepancy(
                                id=f"DISC-{discrepancy_id:04d}",
                                type='different',
                                severity='critical',
                                description=f"Data structure '{data_struct['name']}' differs between design and implementation",
                                design_reference=f"{doc.name}: {data_struct}",
                                implementation_reference=f"{impl_struct}",
                                impact_analysis=self._analyze_data_structure_impact(data_struct['name']),
                                suggested_action="Align data structure definition with implementation",
                                estimated_effort="3-7 days"
                            ))
                            discrepancy_id += 1
        
        console.print(f"[green]Detected {len(self.discrepancies)} discrepancies[/green]")
    
    def _find_implementation_function(self, func_name: str) -> Optional[Dict[str, Any]]:
        """実装で関数を検索"""
        for impl in self.implementations:
            for func in impl.functions:
                if func['name'].lower() == func_name.lower():
                    return func
        return None
    
    def _find_design_function(self, func_name: str) -> Optional[Dict[str, Any]]:
        """設計書で関数を検索"""
        for doc in self.design_docs:
            for section in doc.sections:
                for func in section.get('functions', []):
                    if func.lower() == func_name.lower():
                        return {'name': func, 'document': doc.name, 'section': section['title']}
        return None
    
    def _find_implementation_data_structure(self, struct_name: str) -> Optional[Dict[str, Any]]:
        """実装でデータ構造を検索"""
        for impl in self.implementations:
            for struct in impl.data_structures:
                if struct['name'].lower() == struct_name.lower():
                    return struct
        return None
    
    def _calculate_similarity(self, design_struct: Dict[str, Any], impl_struct: Dict[str, Any]) -> float:
        """データ構造の類似度を計算"""
        design_str = str(design_struct)
        impl_str = str(impl_struct)
        
        return SequenceMatcher(None, design_str, impl_str).ratio()
    
    def _analyze_function_impact(self, func_name: str) -> Dict[str, Any]:
        """関数の影響度を分析"""
        return {
            'business_criticality': 'medium',
            'affected_systems': [],
            'data_impact': 'low',
            'user_impact': 'medium',
            'regulatory_impact': 'none'
        }
    
    def _analyze_data_structure_impact(self, struct_name: str) -> Dict[str, Any]:
        """データ構造の影響度を分析"""
        return {
            'business_criticality': 'high',
            'affected_systems': [],
            'data_impact': 'high',
            'user_impact': 'high',
            'regulatory_impact': 'medium'
        }
    
    def _analyze_impact(self) -> None:
        """影響度分析を実行"""
        console.print("[bold cyan]Analyzing impact...[/bold cyan]")
        
        for discrepancy in self.discrepancies:
            # 影響度の再評価
            if discrepancy.type == 'missing':
                if self._is_critical_function(discrepancy.description):
                    discrepancy.severity = 'critical'
                elif self._is_business_function(discrepancy.description):
                    discrepancy.severity = 'high'
            
            elif discrepancy.type == 'different':
                if self._is_data_structure(discrepancy.description):
                    discrepancy.severity = 'critical'
    
    def _is_critical_function(self, description: str) -> bool:
        """重要な関数かどうかを判定"""
        critical_keywords = ['auth', 'security', 'payment', 'transaction', 'master']
        return any(keyword in description.lower() for keyword in critical_keywords)
    
    def _is_business_function(self, description: str) -> bool:
        """ビジネス関数かどうかを判定"""
        business_keywords = ['report', 'calculate', 'process', 'validate']
        return any(keyword in description.lower() for keyword in business_keywords)
    
    def _is_data_structure(self, description: str) -> bool:
        """データ構造かどうかを判定"""
        return 'data structure' in description.lower()
    
    def _generate_improvement_suggestions(self) -> None:
        """改善提案を生成"""
        console.print("[bold cyan]Generating improvement suggestions...[/bold cyan]")
        
        # 優先度順にソート
        self.discrepancies.sort(key=lambda x: self._get_severity_score(x.severity), reverse=True)
        
        # 改善提案の詳細化
        for discrepancy in self.discrepancies:
            discrepancy.suggested_action = self._generate_detailed_suggestion(discrepancy)
    
    def _get_severity_score(self, severity: str) -> int:
        """重要度スコアを取得"""
        scores = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
        return scores.get(severity, 0)
    
    def _generate_detailed_suggestion(self, discrepancy: Discrepancy) -> str:
        """詳細な改善提案を生成"""
        if discrepancy.type == 'missing':
            return f"Implement function '{discrepancy.description.split(\"'\")[1]}' according to design specification"
        elif discrepancy.type == 'extra':
            return f"Review and document function '{discrepancy.description.split(\"'\")[1]}' or remove if unused"
        elif discrepancy.type == 'different':
            return f"Reconcile data structure definition between design and implementation"
        else:
            return discrepancy.suggested_action
    
    def _generate_reports(self, output_path: Path) -> None:
        """レポートを生成"""
        console.print("[bold cyan]Generating reports...[/bold cyan]")
        
        # サマリーレポート
        self._generate_summary_report(output_path)
        
        # 詳細レポート
        self._generate_detailed_report(output_path)
        
        # 改善計画レポート
        self._generate_improvement_plan(output_path)
        
        # 影響度マトリックス
        self._generate_impact_matrix(output_path)
    
    def _generate_summary_report(self, output_path: Path) -> None:
        """サマリーレポートを生成"""
        table = Table(title="Design-Implementation Validation Summary")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="magenta")
        
        total_discrepancies = len(self.discrepancies)
        critical_count = len([d for d in self.discrepancies if d.severity == 'critical'])
        high_count = len([d for d in self.discrepancies if d.severity == 'high'])
        medium_count = len([d for d in self.discrepancies if d.severity == 'medium'])
        low_count = len([d for d in self.discrepancies if d.severity == 'low'])
        
        table.add_row("Total Discrepancies", str(total_discrepancies))
        table.add_row("Critical Issues", str(critical_count))
        table.add_row("High Priority Issues", str(high_count))
        table.add_row("Medium Priority Issues", str(medium_count))
        table.add_row("Low Priority Issues", str(low_count))
        
        console.print(table)
        
        # JSONファイルとして保存
        summary_data = {
            'total_discrepancies': total_discrepancies,
            'critical_issues': critical_count,
            'high_priority_issues': high_count,
            'medium_priority_issues': medium_count,
            'low_priority_issues': low_count,
            'validation_date': datetime.now().isoformat(),
            'total_design_documents': len(self.design_docs),
            'total_implementations': len(self.implementations)
        }
        
        with open(output_path / 'validation_summary.json', 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, indent=2, ensure_ascii=False)
    
    def _generate_detailed_report(self, output_path: Path) -> None:
        """詳細レポートを生成"""
        # 重要度別のテーブル
        for severity in ['critical', 'high', 'medium', 'low']:
            filtered_discrepancies = [d for d in self.discrepancies if d.severity == severity]
            
            if filtered_discrepancies:
                table = Table(title=f"{severity.title()} Priority Discrepancies")
                table.add_column("ID", style="cyan")
                table.add_column("Type", style="yellow")
                table.add_column("Description", style="white")
                table.add_column("Impact", style="red")
                
                for disc in filtered_discrepancies:
                    table.add_row(
                        disc.id,
                        disc.type,
                        disc.description[:50] + "..." if len(disc.description) > 50 else disc.description,
                        disc.estimated_effort
                    )
                
                console.print(table)
        
        # JSONファイルとして保存
        detailed_data = {
            'discrepancies': [asdict(d) for d in self.discrepancies],
            'design_documents': [asdict(d) for d in self.design_docs],
            'implementations': [asdict(i) for i in self.implementations]
        }
        
        with open(output_path / 'detailed_validation_report.json', 'w', encoding='utf-8') as f:
            json.dump(detailed_data, f, indent=2, ensure_ascii=False)
    
    def _generate_improvement_plan(self, output_path: Path) -> None:
        """改善計画レポートを生成"""
        improvement_plan = {
            'phase_1_critical': [],
            'phase_2_high': [],
            'phase_3_medium': [],
            'phase_4_low': []
        }
        
        for disc in self.discrepancies:
            if disc.severity == 'critical':
                improvement_plan['phase_1_critical'].append(asdict(disc))
            elif disc.severity == 'high':
                improvement_plan['phase_2_high'].append(asdict(disc))
            elif disc.severity == 'medium':
                improvement_plan['phase_3_medium'].append(asdict(disc))
            else:
                improvement_plan['phase_4_low'].append(asdict(disc))
        
        # 改善計画の表示
        console.print(Panel.fit(
            "[bold green]Improvement Plan[/bold green]\n"
            f"Phase 1 (Critical): {len(improvement_plan['phase_1_critical'])} items\n"
            f"Phase 2 (High): {len(improvement_plan['phase_2_high'])} items\n"
            f"Phase 3 (Medium): {len(improvement_plan['phase_3_medium'])} items\n"
            f"Phase 4 (Low): {len(improvement_plan['phase_4_low'])} items",
            border_style="green"
        ))
        
        # JSONファイルとして保存
        with open(output_path / 'improvement_plan.json', 'w', encoding='utf-8') as f:
            json.dump(improvement_plan, f, indent=2, ensure_ascii=False)
    
    def _generate_impact_matrix(self, output_path: Path) -> None:
        """影響度マトリックスを生成"""
        # 影響度マトリックスの作成
        impact_data = []
        
        for disc in self.discrepancies:
            impact_data.append({
                'id': disc.id,
                'severity': disc.severity,
                'type': disc.type,
                'business_impact': disc.impact_analysis.get('business_criticality', 'unknown'),
                'data_impact': disc.impact_analysis.get('data_impact', 'unknown'),
                'user_impact': disc.impact_analysis.get('user_impact', 'unknown'),
                'effort': disc.estimated_effort
            })
        
        # DataFrameとして保存
        df = pd.DataFrame(impact_data)
        df.to_csv(output_path / 'impact_matrix.csv', index=False)
        
        console.print(f"[green]Impact matrix saved to: {output_path / 'impact_matrix.csv'}[/green]")

def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='Design-Implementation Validator')
    parser.add_argument('--design', required=True, help='Directory containing design documents')
    parser.add_argument('--implementation', required=True, help='Directory containing implementation files')
    parser.add_argument('--output', required=True, help='Output directory for validation reports')
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        validator = DesignValidator(args.config)
        validator.validate_design_implementation(args.design, args.implementation, args.output)
        
        console.print(f"\n[bold green]Validation completed![/bold green]")
        console.print(f"Reports generated in: {args.output}")
        
    except Exception as e:
        console.print(f"[bold red]Error: {e}[/bold red]")
        sys.exit(1)

if __name__ == '__main__':
    main() 