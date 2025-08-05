#!/usr/bin/env python3
"""
COBOL Parser - メインフレームCOBOLソースコード解析ツール

IBMメインフレームで開発されたCOBOLソースコードを解析し、
オープン系環境への移植を支援するツールです。

機能:
- COBOLソースコードの構文解析
- データ構造の抽出
- プログラム間の依存関係分析
- 移植対象の特定
- レポート生成
"""

import os
import sys
import re
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import argparse
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
import yaml

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
console = Console()

@dataclass
class CobolProgram:
    """COBOLプログラムの情報を格納するデータクラス"""
    name: str
    file_path: str
    division: str
    program_type: str
    data_structures: List[Dict[str, Any]]
    procedures: List[Dict[str, Any]]
    copybooks: List[str]
    dependencies: List[str]
    complexity_score: float
    lines_of_code: int
    comments: int
    last_modified: Optional[str] = None

@dataclass
class DataStructure:
    """データ構造の情報を格納するデータクラス"""
    name: str
    level: int
    data_type: str
    length: Optional[int]
    occurs: Optional[int]
    redefines: Optional[str]
    picture: Optional[str]
    usage: Optional[str]

class CobolParser:
    """COBOLソースコード解析クラス"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.programs: List[CobolProgram] = []
        self.data_structures: Dict[str, DataStructure] = {}
        
        # COBOL構文パターン
        self.patterns = {
            'program_id': r'PROGRAM-ID\.\s+(\w+)',
            'division': r'^(\w+)\s+DIVISION',
            'section': r'^(\w+)\s+SECTION',
            'paragraph': r'^(\w+)\s*\.',
            'data_item': r'^\s*(\d{2})\s+(\w+)\s+(PIC\s+[^\.]+|COMP|COMP-3|VALUE|OCCURS|REDEFINES)',
            'copy_statement': r'COPY\s+(\w+)',
            'call_statement': r'CALL\s+[\'"]?(\w+)[\'"]?',
            'exec_sql': r'EXEC\s+SQL\s+(.+?)\s+END-EXEC',
            'comment': r'^\s*\*',
            'blank_line': r'^\s*$'
        }
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """設定ファイルを読み込み"""
        default_config = {
            'file_extensions': ['.cbl', '.cob', '.cpy'],
            'encoding': 'cp037',  # EBCDIC
            'output_format': 'json',
            'complexity_threshold': 10.0,
            'max_file_size': 10 * 1024 * 1024  # 10MB
        }
        
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                user_config = yaml.safe_load(f)
                default_config.update(user_config)
        
        return default_config
    
    def analyze_directory(self, source_dir: str, output_dir: str) -> None:
        """ディレクトリ内のCOBOLファイルを解析"""
        source_path = Path(source_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # COBOLファイルを検索
        cobol_files = []
        for ext in self.config['file_extensions']:
            cobol_files.extend(source_path.rglob(f'*{ext}'))
        
        console.print(f"[bold blue]Found {len(cobol_files)} COBOL files[/bold blue]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Analyzing COBOL files...", total=len(cobol_files))
            
            for file_path in cobol_files:
                try:
                    program = self._analyze_file(file_path)
                    if program:
                        self.programs.append(program)
                except Exception as e:
                    logger.error(f"Error analyzing {file_path}: {e}")
                
                progress.advance(task)
        
        # 解析結果を出力
        self._generate_reports(output_path)
        self._generate_mapping_file(output_path)
    
    def _analyze_file(self, file_path: Path) -> Optional[CobolProgram]:
        """個別ファイルを解析"""
        try:
            # ファイルサイズチェック
            if file_path.stat().st_size > self.config['max_file_size']:
                logger.warning(f"File too large: {file_path}")
                return None
            
            # ファイル読み込み
            content = self._read_file(file_path)
            if not content:
                return None
            
            lines = content.split('\n')
            
            # 基本情報の抽出
            program_name = self._extract_program_name(lines)
            division = self._extract_division(lines)
            program_type = self._determine_program_type(lines)
            
            # データ構造の解析
            data_structures = self._analyze_data_structures(lines)
            
            # プロシージャの解析
            procedures = self._analyze_procedures(lines)
            
            # 依存関係の解析
            copybooks = self._extract_copybooks(lines)
            dependencies = self._extract_dependencies(lines)
            
            # 複雑度の計算
            complexity_score = self._calculate_complexity(lines)
            
            # 統計情報
            lines_of_code = len([line for line in lines if not self._is_comment_or_blank(line)])
            comments = len([line for line in lines if self._is_comment(line)])
            
            return CobolProgram(
                name=program_name,
                file_path=str(file_path),
                division=division,
                program_type=program_type,
                data_structures=data_structures,
                procedures=procedures,
                copybooks=copybooks,
                dependencies=dependencies,
                complexity_score=complexity_score,
                lines_of_code=lines_of_code,
                comments=comments,
                last_modified=datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
            )
            
        except Exception as e:
            logger.error(f"Error analyzing {file_path}: {e}")
            return None
    
    def _read_file(self, file_path: Path) -> Optional[str]:
        """ファイルを読み込み（エンコーディング自動判定）"""
        encodings = [self.config['encoding'], 'utf-8', 'shift_jis', 'cp932']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        
        logger.error(f"Could not read file with any encoding: {file_path}")
        return None
    
    def _extract_program_name(self, lines: List[str]) -> str:
        """プログラム名を抽出"""
        for line in lines:
            match = re.search(self.patterns['program_id'], line, re.IGNORECASE)
            if match:
                return match.group(1)
        return "UNKNOWN"
    
    def _extract_division(self, lines: List[str]) -> str:
        """DIVISIONを抽出"""
        for line in lines:
            match = re.search(self.patterns['division'], line, re.IGNORECASE)
            if match:
                return match.group(1)
        return "UNKNOWN"
    
    def _determine_program_type(self, lines: List[str]) -> str:
        """プログラムタイプを判定"""
        content = '\n'.join(lines).upper()
        
        if 'EXEC SQL' in content:
            return 'DB2_PROGRAM'
        elif 'CICS' in content:
            return 'CICS_PROGRAM'
        elif 'IMS' in content:
            return 'IMS_PROGRAM'
        elif 'BATCH' in content or 'JCL' in content:
            return 'BATCH_PROGRAM'
        else:
            return 'GENERAL_PROGRAM'
    
    def _analyze_data_structures(self, lines: List[str]) -> List[Dict[str, Any]]:
        """データ構造を解析"""
        structures = []
        in_data_division = False
        
        for line in lines:
            line = line.strip()
            
            # DATA DIVISIONの開始を検出
            if re.search(r'DATA\s+DIVISION', line, re.IGNORECASE):
                in_data_division = True
                continue
            
            # WORKING-STORAGE SECTIONの終了を検出
            if in_data_division and re.search(r'PROCEDURE\s+DIVISION', line, re.IGNORECASE):
                break
            
            # データ項目を解析
            if in_data_division:
                match = re.search(r'^\s*(\d{2})\s+(\w+)\s+(.+?)(?:\.|$)', line)
                if match:
                    level = int(match.group(1))
                    name = match.group(2)
                    definition = match.group(3)
                    
                    structure = {
                        'level': level,
                        'name': name,
                        'definition': definition,
                        'data_type': self._determine_data_type(definition),
                        'length': self._extract_length(definition),
                        'occurs': self._extract_occurs(definition),
                        'redefines': self._extract_redefines(definition)
                    }
                    structures.append(structure)
        
        return structures
    
    def _determine_data_type(self, definition: str) -> str:
        """データ型を判定"""
        definition = definition.upper()
        
        if 'PIC X' in definition:
            return 'ALPHANUMERIC'
        elif 'PIC 9' in definition:
            return 'NUMERIC'
        elif 'PIC S9' in definition:
            return 'SIGNED_NUMERIC'
        elif 'COMP' in definition:
            return 'COMPUTATIONAL'
        elif 'COMP-3' in definition:
            return 'PACKED_DECIMAL'
        else:
            return 'UNKNOWN'
    
    def _extract_length(self, definition: str) -> Optional[int]:
        """長さを抽出"""
        match = re.search(r'PIC\s+X\((\d+)\)', definition, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        match = re.search(r'PIC\s+9\((\d+)\)', definition, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        return None
    
    def _extract_occurs(self, definition: str) -> Optional[int]:
        """OCCURS句を抽出"""
        match = re.search(r'OCCURS\s+(\d+)', definition, re.IGNORECASE)
        return int(match.group(1)) if match else None
    
    def _extract_redefines(self, definition: str) -> Optional[str]:
        """REDEFINES句を抽出"""
        match = re.search(r'REDEFINES\s+(\w+)', definition, re.IGNORECASE)
        return match.group(1) if match else None
    
    def _analyze_procedures(self, lines: List[str]) -> List[Dict[str, Any]]:
        """プロシージャを解析"""
        procedures = []
        in_procedure_division = False
        
        for line in lines:
            line = line.strip()
            
            # PROCEDURE DIVISIONの開始を検出
            if re.search(r'PROCEDURE\s+DIVISION', line, re.IGNORECASE):
                in_procedure_division = True
                continue
            
            # パラグラフを検出
            if in_procedure_division:
                match = re.search(r'^(\w+)\s*\.', line)
                if match:
                    procedure_name = match.group(1)
                    procedures.append({
                        'name': procedure_name,
                        'type': 'PARAGRAPH'
                    })
        
        return procedures
    
    def _extract_copybooks(self, lines: List[str]) -> List[str]:
        """COPY句を抽出"""
        copybooks = []
        for line in lines:
            match = re.search(self.patterns['copy_statement'], line, re.IGNORECASE)
            if match:
                copybooks.append(match.group(1))
        return list(set(copybooks))
    
    def _extract_dependencies(self, lines: List[str]) -> List[str]:
        """依存関係を抽出"""
        dependencies = []
        content = '\n'.join(lines)
        
        # CALL文を検索
        call_matches = re.findall(self.patterns['call_statement'], content, re.IGNORECASE)
        dependencies.extend(call_matches)
        
        # EXEC SQL文を検索
        sql_matches = re.findall(self.patterns['exec_sql'], content, re.IGNORECASE | re.DOTALL)
        if sql_matches:
            dependencies.append('DB2')
        
        return list(set(dependencies))
    
    def _calculate_complexity(self, lines: List[str]) -> float:
        """複雑度を計算（Cyclomatic Complexity）"""
        complexity = 1  # ベース複雑度
        
        content = '\n'.join(lines).upper()
        
        # 条件分岐をカウント
        complexity += len(re.findall(r'\bIF\b', content))
        complexity += len(re.findall(r'\bELSE\b', content))
        complexity += len(re.findall(r'\bWHEN\b', content))
        complexity += len(re.findall(r'\bPERFORM\b', content))
        complexity += len(re.findall(r'\bCALL\b', content))
        
        return complexity
    
    def _is_comment(self, line: str) -> bool:
        """コメント行かどうかを判定"""
        return bool(re.match(self.patterns['comment'], line))
    
    def _is_comment_or_blank(self, line: str) -> bool:
        """コメントまたは空行かどうかを判定"""
        return self._is_comment(line) or bool(re.match(self.patterns['blank_line'], line))
    
    def _generate_reports(self, output_path: Path) -> None:
        """解析レポートを生成"""
        # サマリーレポート
        self._generate_summary_report(output_path)
        
        # 詳細レポート
        self._generate_detailed_report(output_path)
        
        # 複雑度レポート
        self._generate_complexity_report(output_path)
        
        # 依存関係レポート
        self._generate_dependency_report(output_path)
    
    def _generate_summary_report(self, output_path: Path) -> None:
        """サマリーレポートを生成"""
        table = Table(title="COBOL Analysis Summary")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="magenta")
        
        total_programs = len(self.programs)
        total_lines = sum(p.lines_of_code for p in self.programs)
        total_comments = sum(p.comments for p in self.programs)
        avg_complexity = sum(p.complexity_score for p in self.programs) / total_programs if total_programs > 0 else 0
        
        table.add_row("Total Programs", str(total_programs))
        table.add_row("Total Lines of Code", str(total_lines))
        table.add_row("Total Comments", str(total_comments))
        table.add_row("Average Complexity", f"{avg_complexity:.2f}")
        
        console.print(table)
        
        # JSONファイルとして保存
        summary_data = {
            'total_programs': total_programs,
            'total_lines_of_code': total_lines,
            'total_comments': total_comments,
            'average_complexity': avg_complexity,
            'analysis_date': datetime.now().isoformat()
        }
        
        with open(output_path / 'summary_report.json', 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, indent=2, ensure_ascii=False)
    
    def _generate_detailed_report(self, output_path: Path) -> None:
        """詳細レポートを生成"""
        programs_data = [asdict(program) for program in self.programs]
        
        with open(output_path / 'detailed_report.json', 'w', encoding='utf-8') as f:
            json.dump(programs_data, f, indent=2, ensure_ascii=False)
    
    def _generate_complexity_report(self, output_path: Path) -> None:
        """複雑度レポートを生成"""
        high_complexity = [p for p in self.programs if p.complexity_score > self.config['complexity_threshold']]
        
        if high_complexity:
            table = Table(title="High Complexity Programs")
            table.add_column("Program", style="cyan")
            table.add_column("Complexity", style="red")
            table.add_column("Lines of Code", style="yellow")
            
            for program in sorted(high_complexity, key=lambda x: x.complexity_score, reverse=True):
                table.add_row(program.name, f"{program.complexity_score:.2f}", str(program.lines_of_code))
            
            console.print(table)
        
        # JSONファイルとして保存
        complexity_data = {
            'high_complexity_programs': [asdict(p) for p in high_complexity],
            'threshold': self.config['complexity_threshold']
        }
        
        with open(output_path / 'complexity_report.json', 'w', encoding='utf-8') as f:
            json.dump(complexity_data, f, indent=2, ensure_ascii=False)
    
    def _generate_dependency_report(self, output_path: Path) -> None:
        """依存関係レポートを生成"""
        all_dependencies = set()
        for program in self.programs:
            all_dependencies.update(program.dependencies)
        
        dependency_data = {
            'all_dependencies': list(all_dependencies),
            'program_dependencies': {p.name: p.dependencies for p in self.programs}
        }
        
        with open(output_path / 'dependency_report.json', 'w', encoding='utf-8') as f:
            json.dump(dependency_data, f, indent=2, ensure_ascii=False)
    
    def _generate_mapping_file(self, output_path: Path) -> None:
        """移植マッピングファイルを生成"""
        mapping_data = {
            'migration_mapping': {
                'cobol_to_java': {
                    'data_structures': 'JPA Entities',
                    'procedures': 'Service Methods',
                    'copybooks': 'Shared DTOs',
                    'calls': 'Service Calls',
                    'sql': 'JPA Queries'
                },
                'complexity_guidance': {
                    'low': 'Direct migration',
                    'medium': 'Refactoring recommended',
                    'high': 'Major redesign required'
                }
            },
            'programs': [
                {
                    'name': p.name,
                    'migration_priority': 'HIGH' if p.complexity_score > self.config['complexity_threshold'] else 'MEDIUM',
                    'suggested_approach': self._suggest_migration_approach(p)
                }
                for p in self.programs
            ]
        }
        
        with open(output_path / 'migration_mapping.json', 'w', encoding='utf-8') as f:
            json.dump(mapping_data, f, indent=2, ensure_ascii=False)
    
    def _suggest_migration_approach(self, program: CobolProgram) -> str:
        """移植アプローチを提案"""
        if program.complexity_score > 20:
            return 'Major refactoring required - consider microservices approach'
        elif program.complexity_score > 10:
            return 'Moderate refactoring - break into smaller services'
        else:
            return 'Direct migration possible - maintain current structure'

def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='COBOL Source Code Parser')
    parser.add_argument('--source', required=True, help='Source directory containing COBOL files')
    parser.add_argument('--output', required=True, help='Output directory for analysis reports')
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    console.print(Panel.fit(
        "[bold blue]COBOL Parser[/bold blue]\n"
        "IBM Mainframe COBOL Source Code Analysis Tool",
        border_style="blue"
    ))
    
    try:
        parser = CobolParser(args.config)
        parser.analyze_directory(args.source, args.output)
        
        console.print(f"\n[bold green]Analysis completed![/bold green]")
        console.print(f"Reports generated in: {args.output}")
        
    except Exception as e:
        console.print(f"[bold red]Error: {e}[/bold red]")
        sys.exit(1)

if __name__ == '__main__':
    main() 