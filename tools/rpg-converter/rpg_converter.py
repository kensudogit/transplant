#!/usr/bin/env python3
"""
RPG to Java Converter - IBM AS400 RPGプログラムをJavaソースに変換するツール

IBM AS400上で稼働しているRPGプログラム（RPG/400、RPG III、RPG/ILE）を
Javaソースコードに変換するツールです。

対応形式:
- RPG/400 (Fixed Format)
- RPG III (Fixed Format)
- RPG/ILE (Free Format)
- RPG/ILE (Fixed Format)

出力形式:
- Java (Spring Boot)
- JPA Entity
- Service Layer
- Controller Layer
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
from jinja2 import Template, Environment, FileSystemLoader

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
console = Console()

@dataclass
class RpgField:
    """RPGフィールド定義"""
    name: str
    data_type: str
    length: int
    decimals: int
    description: str
    usage: str  # 'I' (Input), 'O' (Output), 'B' (Both)
    position: int

@dataclass
class RpgFile:
    """RPGファイル定義"""
    name: str
    file_type: str  # 'DISK', 'PRINTER', 'WORKSTN', 'SPECIAL'
    record_format: str
    fields: List[RpgField]
    description: str

@dataclass
class RpgProgram:
    """RPGプログラム定義"""
    name: str
    description: str
    rpg_version: str  # 'RPG400', 'RPGIII', 'RPGILE'
    format_type: str  # 'FIXED', 'FREE'
    files: List[RpgFile]
    fields: List[RpgField]
    calculations: List[str]
    output_specs: List[str]
    indicators: List[str]

@dataclass
class JavaEntity:
    """Javaエンティティ定義"""
    name: str
    table_name: str
    fields: List[Dict[str, Any]]
    relationships: List[Dict[str, Any]]
    annotations: List[str]

@dataclass
class JavaService:
    """Javaサービス定義"""
    name: str
    entity_name: str
    methods: List[Dict[str, Any]]
    dependencies: List[str]

@dataclass
class JavaController:
    """Javaコントローラー定義"""
    name: str
    entity_name: str
    endpoints: List[Dict[str, Any]]
    base_path: str

class RpgToJavaConverter:
    """RPG to Java変換クラス"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.rpg_programs: List[RpgProgram] = []
        self.java_entities: List[JavaEntity] = []
        self.java_services: List[JavaService] = []
        self.java_controllers: List[JavaController] = []
        
        # テンプレートエンジンの初期化
        self.template_env = Environment(
            loader=FileSystemLoader('templates'),
            trim_blocks=True,
            lstrip_blocks=True
        )
        
        # RPGデータ型マッピング
        self.rpg_to_java_mapping = {
            'A': 'String',      # Character
            'N': 'Integer',     # Numeric
            'P': 'BigDecimal',  # Packed Decimal
            'Z': 'BigDecimal',  # Zoned Decimal
            'S': 'Integer',     # Signed Integer
            'F': 'Float',       # Float
            'D': 'LocalDate',   # Date
            'T': 'LocalTime',   # Time
            'L': 'LocalDateTime' # Timestamp
        }
        
        # RPGファイルタイプマッピング
        self.file_type_mapping = {
            'DISK': 'database',
            'PRINTER': 'output',
            'WORKSTN': 'display',
            'SPECIAL': 'special'
        }
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """設定ファイルを読み込み"""
        default_config = {
            'input_extensions': ['.rpg', '.rpgle', '.rpgle400'],
            'output_package': 'com.transplant',
            'generate_entities': True,
            'generate_services': True,
            'generate_controllers': True,
            'generate_repositories': True,
            'use_lombok': True,
            'use_validation': True,
            'use_swagger': True
        }
        
        if config_path and os.path.exists(config_path):
            import yaml
            with open(config_path, 'r', encoding='utf-8') as f:
                user_config = yaml.safe_load(f)
                default_config.update(user_config)
        
        return default_config
    
    def convert_rpg_to_java(self, input_dir: str, output_dir: str) -> None:
        """RPGプログラムをJavaに変換"""
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        console.print(Panel.fit(
            "[bold blue]RPG to Java Converter[/bold blue]\n"
            "IBM AS400 RPGプログラムをJavaソースに変換",
            border_style="blue"
        ))
        
        # RPGプログラムの解析
        self._parse_rpg_programs(input_path)
        
        # Javaコードの生成
        self._generate_java_code(output_path)
        
        # 変換レポートの生成
        self._generate_conversion_report(output_path)
        
        console.print(f"[green]Conversion completed! Output directory: {output_path}[/green]")
    
    def _parse_rpg_programs(self, input_path: Path) -> None:
        """RPGプログラムを解析"""
        console.print("[bold cyan]Parsing RPG programs...[/bold cyan]")
        
        rpg_files = []
        for ext in self.config['input_extensions']:
            rpg_files.extend(input_path.rglob(f'*{ext}'))
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Processing RPG programs...", total=len(rpg_files))
            
            for file_path in rpg_files:
                try:
                    program = self._parse_single_rpg_program(file_path)
                    if program:
                        self.rpg_programs.append(program)
                except Exception as e:
                    logger.error(f"Error parsing RPG program {file_path}: {e}")
                
                progress.advance(task)
        
        console.print(f"[green]Parsed {len(self.rpg_programs)} RPG programs[/green]")
    
    def _parse_single_rpg_program(self, file_path: Path) -> Optional[RpgProgram]:
        """単一のRPGプログラムを解析"""
        try:
            content = self._read_file(file_path)
            if not content:
                return None
            
            # RPGバージョンとフォーマットの判定
            rpg_version, format_type = self._determine_rpg_version(content)
            
            # プログラム名の抽出
            program_name = self._extract_program_name(content, rpg_version)
            
            # ファイル仕様の解析
            files = self._parse_file_specifications(content, rpg_version, format_type)
            
            # フィールド仕様の解析
            fields = self._parse_field_specifications(content, rpg_version, format_type)
            
            # 計算仕様の解析
            calculations = self._parse_calculation_specifications(content, rpg_version, format_type)
            
            # 出力仕様の解析
            output_specs = self._parse_output_specifications(content, rpg_version, format_type)
            
            # インジケーターの解析
            indicators = self._parse_indicators(content, rpg_version, format_type)
            
            return RpgProgram(
                name=program_name,
                description=f"Converted from {file_path.name}",
                rpg_version=rpg_version,
                format_type=format_type,
                files=files,
                fields=fields,
                calculations=calculations,
                output_specs=output_specs,
                indicators=indicators
            )
            
        except Exception as e:
            logger.error(f"Error parsing RPG program {file_path}: {e}")
            return None
    
    def _determine_rpg_version(self, content: str) -> Tuple[str, str]:
        """RPGバージョンとフォーマットを判定"""
        lines = content.split('\n')
        
        # 最初の行をチェック
        first_line = lines[0].strip()
        
        # RPG/ILE Free Format
        if first_line.startswith('**FREE') or first_line.startswith('**RPGILE'):
            return 'RPGILE', 'FREE'
        
        # RPG/ILE Fixed Format
        if len(first_line) >= 6 and first_line[5] in ['F', 'I', 'C', 'O']:
            return 'RPGILE', 'FIXED'
        
        # RPG/400 Fixed Format
        if len(first_line) >= 6 and first_line[5] in ['F', 'I', 'C', 'O']:
            return 'RPG400', 'FIXED'
        
        # RPG III Fixed Format
        return 'RPGIII', 'FIXED'
    
    def _extract_program_name(self, content: str, rpg_version: str) -> str:
        """プログラム名を抽出"""
        lines = content.split('\n')
        
        for line in lines:
            if rpg_version == 'RPGILE' and line.strip().startswith('**RPGILE'):
                # RPG/ILE Free Format
                match = re.search(r'\*\*RPGILE\s+(\w+)', line)
                if match:
                    return match.group(1)
            
            elif len(line) >= 6 and line[5] == 'H':
                # Header specification
                if rpg_version in ['RPGILE', 'RPG400']:
                    # Position 7-21: Program name
                    program_name = line[6:21].strip()
                    if program_name:
                        return program_name
        
        # デフォルト名
        return "RpgProgram"
    
    def _parse_file_specifications(self, content: str, rpg_version: str, format_type: str) -> List[RpgFile]:
        """ファイル仕様を解析"""
        files = []
        lines = content.split('\n')
        
        for line in lines:
            if self._is_file_specification(line, rpg_version, format_type):
                file_spec = self._parse_file_specification_line(line, rpg_version, format_type)
                if file_spec:
                    files.append(file_spec)
        
        return files
    
    def _is_file_specification(self, line: str, rpg_version: str, format_type: str) -> bool:
        """ファイル仕様行かどうかを判定"""
        if format_type == 'FREE':
            return line.strip().startswith('**FILE')
        else:
            return len(line) >= 6 and line[5] == 'F'
    
    def _parse_file_specification_line(self, line: str, rpg_version: str, format_type: str) -> Optional[RpgFile]:
        """ファイル仕様行を解析"""
        try:
            if format_type == 'FREE':
                # Free Format
                match = re.search(r'\*\*FILE\s+(\w+)\s+(\w+)', line)
                if match:
                    file_name = match.group(1)
                    file_type = match.group(2)
                    return RpgFile(
                        name=file_name,
                        file_type=file_type,
                        record_format="",
                        fields=[],
                        description=f"File: {file_name}"
                    )
            else:
                # Fixed Format
                if len(line) >= 6 and line[5] == 'F':
                    file_name = line[6:21].strip()
                    file_type = line[21:26].strip()
                    record_format = line[26:31].strip()
                    
                    return RpgFile(
                        name=file_name,
                        file_type=file_type,
                        record_format=record_format,
                        fields=[],
                        description=f"File: {file_name}"
                    )
        except Exception as e:
            logger.error(f"Error parsing file specification: {e}")
        
        return None
    
    def _parse_field_specifications(self, content: str, rpg_version: str, format_type: str) -> List[RpgField]:
        """フィールド仕様を解析"""
        fields = []
        lines = content.split('\n')
        
        for line in lines:
            if self._is_field_specification(line, rpg_version, format_type):
                field_spec = self._parse_field_specification_line(line, rpg_version, format_type)
                if field_spec:
                    fields.append(field_spec)
        
        return fields
    
    def _is_field_specification(self, line: str, rpg_version: str, format_type: str) -> bool:
        """フィールド仕様行かどうかを判定"""
        if format_type == 'FREE':
            return line.strip().startswith('**FIELD')
        else:
            return len(line) >= 6 and line[5] == 'I'
    
    def _parse_field_specification_line(self, line: str, rpg_version: str, format_type: str) -> Optional[RpgField]:
        """フィールド仕様行を解析"""
        try:
            if format_type == 'FREE':
                # Free Format
                match = re.search(r'\*\*FIELD\s+(\w+)\s+(\w+)\s+(\d+)(?:\.(\d+))?', line)
                if match:
                    field_name = match.group(1)
                    data_type = match.group(2)
                    length = int(match.group(3))
                    decimals = int(match.group(4)) if match.group(4) else 0
                    
                    return RpgField(
                        name=field_name,
                        data_type=data_type,
                        length=length,
                        decimals=decimals,
                        description=f"Field: {field_name}",
                        usage='B',
                        position=0
                    )
            else:
                # Fixed Format
                if len(line) >= 6 and line[5] == 'I':
                    field_name = line[6:21].strip()
                    data_type = line[21:22]
                    length = int(line[22:26]) if line[22:26].strip() else 0
                    decimals = int(line[26:28]) if line[26:28].strip() else 0
                    usage = line[28:29] if len(line) > 28 else 'B'
                    
                    return RpgField(
                        name=field_name,
                        data_type=data_type,
                        length=length,
                        decimals=decimals,
                        description=f"Field: {field_name}",
                        usage=usage,
                        position=0
                    )
        except Exception as e:
            logger.error(f"Error parsing field specification: {e}")
        
        return None
    
    def _parse_calculation_specifications(self, content: str, rpg_version: str, format_type: str) -> List[str]:
        """計算仕様を解析"""
        calculations = []
        lines = content.split('\n')
        
        for line in lines:
            if self._is_calculation_specification(line, rpg_version, format_type):
                calc_spec = self._extract_calculation_specification(line, rpg_version, format_type)
                if calc_spec:
                    calculations.append(calc_spec)
        
        return calculations
    
    def _is_calculation_specification(self, line: str, rpg_version: str, format_type: str) -> bool:
        """計算仕様行かどうかを判定"""
        if format_type == 'FREE':
            return not line.strip().startswith('**') and '=' in line
        else:
            return len(line) >= 6 and line[5] == 'C'
    
    def _extract_calculation_specification(self, line: str, rpg_version: str, format_type: str) -> Optional[str]:
        """計算仕様を抽出"""
        try:
            if format_type == 'FREE':
                # Free Format
                return line.strip()
            else:
                # Fixed Format
                if len(line) >= 6 and line[5] == 'C':
                    return line[6:].strip()
        except Exception as e:
            logger.error(f"Error extracting calculation specification: {e}")
        
        return None
    
    def _parse_output_specifications(self, content: str, rpg_version: str, format_type: str) -> List[str]:
        """出力仕様を解析"""
        output_specs = []
        lines = content.split('\n')
        
        for line in lines:
            if self._is_output_specification(line, rpg_version, format_type):
                output_spec = self._extract_output_specification(line, rpg_version, format_type)
                if output_spec:
                    output_specs.append(output_spec)
        
        return output_specs
    
    def _is_output_specification(self, line: str, rpg_version: str, format_type: str) -> bool:
        """出力仕様行かどうかを判定"""
        if format_type == 'FREE':
            return line.strip().startswith('**OUTPUT')
        else:
            return len(line) >= 6 and line[5] == 'O'
    
    def _extract_output_specification(self, line: str, rpg_version: str, format_type: str) -> Optional[str]:
        """出力仕様を抽出"""
        try:
            if format_type == 'FREE':
                # Free Format
                return line.strip()
            else:
                # Fixed Format
                if len(line) >= 6 and line[5] == 'O':
                    return line[6:].strip()
        except Exception as e:
            logger.error(f"Error extracting output specification: {e}")
        
        return None
    
    def _parse_indicators(self, content: str, rpg_version: str, format_type: str) -> List[str]:
        """インジケーターを解析"""
        indicators = []
        lines = content.split('\n')
        
        for line in lines:
            if self._is_indicator_specification(line, rpg_version, format_type):
                indicator = self._extract_indicator(line, rpg_version, format_type)
                if indicator:
                    indicators.append(indicator)
        
        return indicators
    
    def _is_indicator_specification(self, line: str, rpg_version: str, format_type: str) -> bool:
        """インジケーター仕様行かどうかを判定"""
        if format_type == 'FREE':
            return line.strip().startswith('**INDICATOR')
        else:
            return len(line) >= 6 and line[5] == 'I' and 'IN' in line[21:26]
    
    def _extract_indicator(self, line: str, rpg_version: str, format_type: str) -> Optional[str]:
        """インジケーターを抽出"""
        try:
            if format_type == 'FREE':
                # Free Format
                match = re.search(r'\*\*INDICATOR\s+(\w+)', line)
                if match:
                    return match.group(1)
            else:
                # Fixed Format
                if len(line) >= 6 and line[5] == 'I' and 'IN' in line[21:26]:
                    return line[6:21].strip()
        except Exception as e:
            logger.error(f"Error extracting indicator: {e}")
        
        return None
    
    def _read_file(self, file_path: Path) -> Optional[str]:
        """ファイルを読み込み"""
        encodings = ['utf-8', 'shift_jis', 'cp932', 'cp037', 'ebcdic-cp-us']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        
        logger.error(f"Could not read file with any encoding: {file_path}")
        return None
    
    def _generate_java_code(self, output_path: Path) -> None:
        """Javaコードを生成"""
        console.print("[bold cyan]Generating Java code...[/bold cyan]")
        
        for program in self.rpg_programs:
            try:
                # Javaエンティティの生成
                if self.config['generate_entities']:
                    self._generate_java_entity(program, output_path)
                
                # Javaサービスの生成
                if self.config['generate_services']:
                    self._generate_java_service(program, output_path)
                
                # Javaコントローラーの生成
                if self.config['generate_controllers']:
                    self._generate_java_controller(program, output_path)
                
                # Javaリポジトリの生成
                if self.config['generate_repositories']:
                    self._generate_java_repository(program, output_path)
                
            except Exception as e:
                logger.error(f"Error generating Java code for {program.name}: {e}")
    
    def _generate_java_entity(self, program: RpgProgram, output_path: Path) -> None:
        """Javaエンティティを生成"""
        entities_dir = output_path / 'java' / 'entities'
        entities_dir.mkdir(parents=True, exist_ok=True)
        
        # データベースファイルからエンティティを生成
        for file_spec in program.files:
            if file_spec.file_type == 'DISK':
                entity = self._create_entity_from_file(file_spec, program)
                
                # テンプレートを使用してJavaコードを生成
                template = self.template_env.get_template('entity.java.j2')
                java_code = template.render(entity=entity)
                
                entity_file = entities_dir / f"{entity['name']}.java"
                with open(entity_file, 'w', encoding='utf-8') as f:
                    f.write(java_code)
    
    def _create_entity_from_file(self, file_spec: RpgFile, program: RpgProgram) -> Dict[str, Any]:
        """ファイル仕様からエンティティを作成"""
        entity_fields = []
        
        # ファイルのフィールドをJavaフィールドに変換
        for field in file_spec.fields:
            java_field = {
                'name': field.name,
                'java_type': self.rpg_to_java_mapping.get(field.data_type, 'String'),
                'column_name': field.name.upper(),
                'length': field.length if field.data_type == 'A' else None,
                'nullable': True,
                'primary_key': False,
                'unique': False,
                'description': field.description
            }
            entity_fields.append(java_field)
        
        return {
            'name': f"{file_spec.name.title()}Entity",
            'table_name': file_spec.name.upper(),
            'fields': entity_fields,
            'relationships': [],
            'annotations': ['@Entity', '@Table']
        }
    
    def _generate_java_service(self, program: RpgProgram, output_path: Path) -> None:
        """Javaサービスを生成"""
        services_dir = output_path / 'java' / 'services'
        services_dir.mkdir(parents=True, exist_ok=True)
        
        for file_spec in program.files:
            if file_spec.file_type == 'DISK':
                service = self._create_service_from_program(program, file_spec)
                
                # テンプレートを使用してJavaコードを生成
                template = self.template_env.get_template('service.java.j2')
                java_code = template.render(service=service)
                
                service_file = services_dir / f"{service['name']}.java"
                with open(service_file, 'w', encoding='utf-8') as f:
                    f.write(java_code)
    
    def _create_service_from_program(self, program: RpgProgram, file_spec: RpgFile) -> Dict[str, Any]:
        """プログラムからサービスを作成"""
        methods = []
        
        # 基本的なCRUDメソッドを追加
        methods.extend([
            {'name': 'findAll', 'type': 'findAll', 'return_type': f'List<{file_spec.name.title()}Entity>'},
            {'name': 'findById', 'type': 'findById', 'return_type': f'Optional<{file_spec.name.title()}Entity>'},
            {'name': 'save', 'type': 'save', 'return_type': f'{file_spec.name.title()}Entity'},
            {'name': 'update', 'type': 'update', 'return_type': f'{file_spec.name.title()}Entity'},
            {'name': 'delete', 'type': 'delete', 'return_type': 'void'}
        ])
        
        # 計算仕様からカスタムメソッドを追加
        for calc in program.calculations:
            method = self._create_method_from_calculation(calc)
            if method:
                methods.append(method)
        
        return {
            'name': f"{file_spec.name.title()}Service",
            'entity_name': f"{file_spec.name.title()}Entity",
            'methods': methods,
            'dependencies': [f"{file_spec.name.title()}Repository"]
        }
    
    def _create_method_from_calculation(self, calculation: str) -> Optional[Dict[str, Any]]:
        """計算仕様からメソッドを作成"""
        try:
            # 基本的な計算仕様の解析
            if '=' in calculation:
                parts = calculation.split('=')
                if len(parts) == 2:
                    target = parts[0].strip()
                    expression = parts[1].strip()
                    
                    return {
                        'name': f"calculate{target.title()}",
                        'type': 'custom',
                        'return_type': 'void',
                        'parameters': [],
                        'description': f"Calculate {target} based on {expression}"
                    }
        except Exception as e:
            logger.error(f"Error creating method from calculation: {e}")
        
        return None
    
    def _generate_java_controller(self, program: RpgProgram, output_path: Path) -> None:
        """Javaコントローラーを生成"""
        controllers_dir = output_path / 'java' / 'controllers'
        controllers_dir.mkdir(parents=True, exist_ok=True)
        
        for file_spec in program.files:
            if file_spec.file_type == 'DISK':
                controller = self._create_controller_from_program(program, file_spec)
                
                # テンプレートを使用してJavaコードを生成
                template = self.template_env.get_template('controller.java.j2')
                java_code = template.render(controller=controller)
                
                controller_file = controllers_dir / f"{controller['name']}.java"
                with open(controller_file, 'w', encoding='utf-8') as f:
                    f.write(java_code)
    
    def _create_controller_from_program(self, program: RpgProgram, file_spec: RpgFile) -> Dict[str, Any]:
        """プログラムからコントローラーを作成"""
        endpoints = [
            {'method': 'GET', 'path': '', 'handler': 'getAll'},
            {'method': 'GET', 'path': '/{id}', 'handler': 'getById'},
            {'method': 'POST', 'path': '', 'handler': 'create'},
            {'method': 'PUT', 'path': '/{id}', 'handler': 'update'},
            {'method': 'DELETE', 'path': '/{id}', 'handler': 'delete'}
        ]
        
        return {
            'name': f"{file_spec.name.title()}Controller",
            'entity_name': f"{file_spec.name.title()}Entity",
            'endpoints': endpoints,
            'base_path': f"/api/{file_spec.name.lower()}s"
        }
    
    def _generate_java_repository(self, program: RpgProgram, output_path: Path) -> None:
        """Javaリポジトリを生成"""
        repositories_dir = output_path / 'java' / 'repositories'
        repositories_dir.mkdir(parents=True, exist_ok=True)
        
        for file_spec in program.files:
            if file_spec.file_type == 'DISK':
                repository = self._create_repository_from_file(file_spec)
                
                # テンプレートを使用してJavaコードを生成
                template = self.template_env.get_template('repository.java.j2')
                java_code = template.render(repository=repository)
                
                repository_file = repositories_dir / f"{repository['name']}.java"
                with open(repository_file, 'w', encoding='utf-8') as f:
                    f.write(java_code)
    
    def _create_repository_from_file(self, file_spec: RpgFile) -> Dict[str, Any]:
        """ファイル仕様からリポジトリを作成"""
        return {
            'name': f"{file_spec.name.title()}Repository",
            'entity_name': f"{file_spec.name.title()}Entity",
            'entity_type': f"{file_spec.name.title()}Entity",
            'id_type': 'Long'
        }
    
    def _generate_conversion_report(self, output_path: Path) -> None:
        """変換レポートを生成"""
        console.print("[bold cyan]Generating conversion report...[/bold cyan]")
        
        report_data = {
            'conversion_summary': {
                'total_rpg_programs': len(self.rpg_programs),
                'converted_entities': len([f for f in self.rpg_programs for file_spec in f.files if file_spec.file_type == 'DISK']),
                'converted_services': len(self.rpg_programs),
                'converted_controllers': len(self.rpg_programs),
                'conversion_date': datetime.now().isoformat()
            },
            'rpg_programs': [
                {
                    'name': program.name,
                    'rpg_version': program.rpg_version,
                    'format_type': program.format_type,
                    'files': [asdict(file_spec) for file_spec in program.files],
                    'fields': [asdict(field) for field in program.fields],
                    'calculations_count': len(program.calculations)
                }
                for program in self.rpg_programs
            ]
        }
        
        # JSONレポート
        report_file = output_path / 'conversion_report.json'
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        # サマリーテーブルの表示
        table = Table(title="RPG to Java Conversion Summary")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="magenta")
        
        table.add_row("Total RPG Programs", str(report_data['conversion_summary']['total_rpg_programs']))
        table.add_row("Converted Entities", str(report_data['conversion_summary']['converted_entities']))
        table.add_row("Converted Services", str(report_data['conversion_summary']['converted_services']))
        table.add_row("Converted Controllers", str(report_data['conversion_summary']['converted_controllers']))
        
        console.print(table)

def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='RPG to Java Converter')
    parser.add_argument('--input', required=True, help='Directory containing RPG programs')
    parser.add_argument('--output', required=True, help='Output directory for Java code')
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        converter = RpgToJavaConverter(args.config)
        converter.convert_rpg_to_java(args.input, args.output)
        
        console.print(f"\n[bold green]Conversion completed![/bold green]")
        console.print(f"Java code available in: {args.output}")
        
    except Exception as e:
        console.print(f"[bold red]Error: {e}[/bold red]")
        sys.exit(1)

if __name__ == '__main__':
    main() 