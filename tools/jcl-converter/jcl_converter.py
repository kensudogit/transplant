#!/usr/bin/env python3
"""
JCL Converter - メインフレームJCL変換ツール

IBMメインフレームのJCL（Job Control Language）を
オープン系環境のシェルスクリプトに変換するツールです。

機能:
- JCLジョブの解析
- シェルスクリプトへの変換
- 依存関係の抽出
- 実行順序の最適化
- エラーハンドリングの追加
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
class JclJob:
    """JCLジョブの情報を格納するデータクラス"""
    name: str
    file_path: str
    job_card: Dict[str, str]
    steps: List[Dict[str, Any]]
    dependencies: List[str]
    estimated_runtime: int
    priority: int
    resources: Dict[str, Any]

@dataclass
class ShellScript:
    """シェルスクリプトの情報を格納するデータクラス"""
    name: str
    file_path: str
    commands: List[str]
    environment_vars: Dict[str, str]
    error_handling: List[str]
    logging: Dict[str, str]

class JclConverter:
    """JCL変換クラス"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.jobs: List[JclJob] = []
        self.scripts: List[ShellScript] = []
        
        # JCL構文パターン
        self.patterns = {
            'job_card': r'^//\s*(\w+)\s+JOB\s+(.+)$',
            'exec_card': r'^//\s*(\w+)\s+EXEC\s+(.+)$',
            'dd_card': r'^//\s*(\w+)\s+DD\s+(.+)$',
            'comment': r'^//\*',
            'blank_line': r'^\s*$',
            'step_name': r'^//\s*(\w+)\s+EXEC',
            'pgm_name': r'PGM=(\w+)',
            'parm': r'PARM=([^,\s]+)',
            'dd_dsn': r'DSN=([^,\s]+)',
            'dd_disp': r'DISP=([^,\s]+)',
            'dd_unit': r'UNIT=([^,\s]+)',
            'dd_space': r'SPACE=([^,\s]+)'
        }
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """設定ファイルを読み込み"""
        default_config = {
            'file_extensions': ['.jcl', '.job'],
            'encoding': 'cp037',  # EBCDIC
            'output_format': 'bash',
            'add_error_handling': True,
            'add_logging': True,
            'parallel_execution': False,
            'max_file_size': 5 * 1024 * 1024  # 5MB
        }
        
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                user_config = yaml.safe_load(f)
                default_config.update(user_config)
        
        return default_config
    
    def convert_directory(self, input_dir: str, output_dir: str) -> None:
        """ディレクトリ内のJCLファイルを変換"""
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # JCLファイルを検索
        jcl_files = []
        for ext in self.config['file_extensions']:
            jcl_files.extend(input_path.rglob(f'*{ext}'))
        
        console.print(f"[bold blue]Found {len(jcl_files)} JCL files[/bold blue]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Converting JCL files...", total=len(jcl_files))
            
            for file_path in jcl_files:
                try:
                    job = self._parse_jcl_file(file_path)
                    if job:
                        self.jobs.append(job)
                        script = self._convert_to_shell_script(job, output_path)
                        if script:
                            self.scripts.append(script)
                except Exception as e:
                    logger.error(f"Error converting {file_path}: {e}")
                
                progress.advance(task)
        
        # 変換結果を出力
        self._generate_conversion_report(output_path)
        self._generate_docker_compose(output_path)
    
    def _parse_jcl_file(self, file_path: Path) -> Optional[JclJob]:
        """JCLファイルを解析"""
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
            
            # JOBカードの解析
            job_card = self._parse_job_card(lines)
            
            # ステップの解析
            steps = self._parse_steps(lines)
            
            # 依存関係の解析
            dependencies = self._extract_dependencies(lines)
            
            # 実行時間の推定
            estimated_runtime = self._estimate_runtime(steps)
            
            # 優先度の抽出
            priority = self._extract_priority(job_card)
            
            # リソース要件の抽出
            resources = self._extract_resources(job_card, steps)
            
            return JclJob(
                name=job_card.get('jobname', file_path.stem),
                file_path=str(file_path),
                job_card=job_card,
                steps=steps,
                dependencies=dependencies,
                estimated_runtime=estimated_runtime,
                priority=priority,
                resources=resources
            )
            
        except Exception as e:
            logger.error(f"Error parsing {file_path}: {e}")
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
    
    def _parse_job_card(self, lines: List[str]) -> Dict[str, str]:
        """JOBカードを解析"""
        job_card = {}
        
        for line in lines:
            match = re.search(self.patterns['job_card'], line)
            if match:
                jobname = match.group(1)
                parameters = match.group(2)
                
                job_card['jobname'] = jobname
                
                # パラメータを解析
                if 'CLASS=' in parameters:
                    job_card['class'] = re.search(r'CLASS=(\w+)', parameters).group(1)
                if 'MSGCLASS=' in parameters:
                    job_card['msgclass'] = re.search(r'MSGCLASS=(\w+)', parameters).group(1)
                if 'MSGLEVEL=' in parameters:
                    job_card['msglevel'] = re.search(r'MSGLEVEL=(\w+)', parameters).group(1)
                if 'NOTIFY=' in parameters:
                    job_card['notify'] = re.search(r'NOTIFY=(\w+)', parameters).group(1)
                if 'PRTY=' in parameters:
                    job_card['priority'] = re.search(r'PRTY=(\d+)', parameters).group(1)
                if 'TIME=' in parameters:
                    job_card['time'] = re.search(r'TIME=(\w+)', parameters).group(1)
                
                break
        
        return job_card
    
    def _parse_steps(self, lines: List[str]) -> List[Dict[str, Any]]:
        """EXECステップを解析"""
        steps = []
        current_step = None
        
        for line in lines:
            line = line.strip()
            
            # EXECカードの開始
            match = re.search(self.patterns['exec_card'], line)
            if match:
                if current_step:
                    steps.append(current_step)
                
                step_name = match.group(1)
                parameters = match.group(2)
                
                current_step = {
                    'name': step_name,
                    'parameters': parameters,
                    'program': self._extract_program_name(parameters),
                    'parm': self._extract_parm(parameters),
                    'dd_statements': []
                }
            
            # DDカードの解析
            elif current_step and re.search(self.patterns['dd_card'], line):
                dd_match = re.search(self.patterns['dd_card'], line)
                dd_name = dd_match.group(1)
                dd_parameters = dd_match.group(2)
                
                dd_statement = {
                    'name': dd_name,
                    'parameters': dd_parameters,
                    'dsn': self._extract_dsn(dd_parameters),
                    'disp': self._extract_disp(dd_parameters),
                    'unit': self._extract_unit(dd_parameters),
                    'space': self._extract_space(dd_parameters)
                }
                
                current_step['dd_statements'].append(dd_statement)
        
        # 最後のステップを追加
        if current_step:
            steps.append(current_step)
        
        return steps
    
    def _extract_program_name(self, parameters: str) -> Optional[str]:
        """プログラム名を抽出"""
        match = re.search(self.patterns['pgm_name'], parameters)
        return match.group(1) if match else None
    
    def _extract_parm(self, parameters: str) -> Optional[str]:
        """PARMを抽出"""
        match = re.search(self.patterns['parm'], parameters)
        return match.group(1) if match else None
    
    def _extract_dsn(self, parameters: str) -> Optional[str]:
        """DSNを抽出"""
        match = re.search(self.patterns['dd_dsn'], parameters)
        return match.group(1) if match else None
    
    def _extract_disp(self, parameters: str) -> Optional[str]:
        """DISPを抽出"""
        match = re.search(self.patterns['dd_disp'], parameters)
        return match.group(1) if match else None
    
    def _extract_unit(self, parameters: str) -> Optional[str]:
        """UNITを抽出"""
        match = re.search(self.patterns['dd_unit'], parameters)
        return match.group(1) if match else None
    
    def _extract_space(self, parameters: str) -> Optional[str]:
        """SPACEを抽出"""
        match = re.search(self.patterns['dd_space'], parameters)
        return match.group(1) if match else None
    
    def _extract_dependencies(self, lines: List[str]) -> List[str]:
        """依存関係を抽出"""
        dependencies = []
        content = '\n'.join(lines)
        
        # CONDパラメータを検索
        cond_matches = re.findall(r'COND=\((\d+)\)', content)
        dependencies.extend(cond_matches)
        
        # データセット依存関係を検索
        dsn_matches = re.findall(r'DSN=([^,\s]+)', content)
        dependencies.extend(dsn_matches)
        
        return list(set(dependencies))
    
    def _estimate_runtime(self, steps: List[Dict[str, Any]]) -> int:
        """実行時間を推定（分単位）"""
        total_time = 0
        
        for step in steps:
            # プログラムタイプに基づいて時間を推定
            program = step.get('program', '').upper()
            
            if 'SORT' in program:
                total_time += 30  # ソート処理
            elif 'COBOL' in program:
                total_time += 10  # COBOLプログラム
            elif 'DB2' in program:
                total_time += 15  # DB2処理
            else:
                total_time += 5   # その他
        
        return total_time
    
    def _extract_priority(self, job_card: Dict[str, str]) -> int:
        """優先度を抽出"""
        priority_str = job_card.get('priority', '0')
        try:
            return int(priority_str)
        except ValueError:
            return 0
    
    def _extract_resources(self, job_card: Dict[str, str], steps: List[Dict[str, Any]]) -> Dict[str, Any]:
        """リソース要件を抽出"""
        resources = {
            'memory': '512M',
            'cpu': '1',
            'disk': '1G'
        }
        
        # クラスに基づいてリソースを調整
        job_class = job_card.get('class', 'A')
        if job_class in ['S', 'T']:  # システムジョブ
            resources['memory'] = '1G'
            resources['cpu'] = '2'
        elif job_class in ['1', '2']:  # 高優先度ジョブ
            resources['memory'] = '2G'
            resources['cpu'] = '4'
        
        return resources
    
    def _convert_to_shell_script(self, job: JclJob, output_path: Path) -> Optional[ShellScript]:
        """JCLジョブをシェルスクリプトに変換"""
        try:
            script_name = f"{job.name}.sh"
            script_path = output_path / script_name
            
            commands = []
            environment_vars = {}
            error_handling = []
            logging_config = {}
            
            # ヘッダーコメント
            commands.append("#!/bin/bash")
            commands.append(f"# Converted from JCL: {job.file_path}")
            commands.append(f"# Job Name: {job.name}")
            commands.append(f"# Conversion Date: {datetime.now().isoformat()}")
            commands.append("")
            
            # 環境変数の設定
            environment_vars.update({
                'JOB_NAME': job.name,
                'JOB_CLASS': job.job_card.get('class', 'A'),
                'LOG_LEVEL': 'INFO'
            })
            
            # エラーハンドリングの追加
            if self.config['add_error_handling']:
                error_handling.extend([
                    "set -e  # Exit on any error",
                    "trap 'echo \"Error occurred at line $LINENO\"; exit 1' ERR",
                    ""
                ])
            
            # ログ設定の追加
            if self.config['add_logging']:
                logging_config = {
                    'log_file': f"/var/log/jobs/{job.name}.log",
                    'log_level': 'INFO'
                }
                commands.extend([
                    f"LOG_FILE=\"{logging_config['log_file']}\"",
                    "exec 1> >(tee -a \"$LOG_FILE\") 2>&1",
                    "echo \"$(date): Starting job $JOB_NAME\"",
                    ""
                ])
            
            # 各ステップを変換
            for i, step in enumerate(job.steps, 1):
                step_commands = self._convert_step(step, i)
                commands.extend(step_commands)
                commands.append("")
            
            # 終了処理
            commands.extend([
                "echo \"$(date): Job $JOB_NAME completed successfully\"",
                "exit 0"
            ])
            
            # スクリプトファイルを生成
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(error_handling + commands))
            
            # 実行権限を付与
            os.chmod(script_path, 0o755)
            
            return ShellScript(
                name=script_name,
                file_path=str(script_path),
                commands=commands,
                environment_vars=environment_vars,
                error_handling=error_handling,
                logging=logging_config
            )
            
        except Exception as e:
            logger.error(f"Error converting job {job.name}: {e}")
            return None
    
    def _convert_step(self, step: Dict[str, Any], step_number: int) -> List[str]:
        """個別ステップを変換"""
        commands = []
        
        program = step.get('program', '')
        parm = step.get('parm', '')
        
        commands.append(f"echo \"Step {step_number}: {step['name']}\"")
        
        # プログラムタイプに基づいて変換
        if 'SORT' in program.upper():
            commands.extend(self._convert_sort_step(step))
        elif 'COBOL' in program.upper():
            commands.extend(self._convert_cobol_step(step))
        elif 'DB2' in program.upper():
            commands.extend(self._convert_db2_step(step))
        else:
            commands.extend(self._convert_general_step(step))
        
        commands.append(f"echo \"Step {step_number} completed\"")
        
        return commands
    
    def _convert_sort_step(self, step: Dict[str, Any]) -> List[str]:
        """SORTステップを変換"""
        commands = []
        
        # 入力ファイルと出力ファイルを特定
        input_file = None
        output_file = None
        
        for dd in step.get('dd_statements', []):
            if dd['name'] == 'SORTIN':
                input_file = dd.get('dsn', '/tmp/input.dat')
            elif dd['name'] == 'SORTOUT':
                output_file = dd.get('dsn', '/tmp/output.dat')
        
        if input_file and output_file:
            commands.append(f"sort {input_file} > {output_file}")
        else:
            commands.append("# SORT step - manual conversion required")
        
        return commands
    
    def _convert_cobol_step(self, step: Dict[str, Any]) -> List[str]:
        """COBOLステップを変換"""
        commands = []
        
        program = step.get('program', '')
        parm = step.get('parm', '')
        
        # COBOLプログラムの実行
        commands.append(f"# COBOL program: {program}")
        
        # パラメータがある場合
        if parm:
            commands.append(f"echo \"Parameters: {parm}\"")
        
        # 実際の実行コマンド（環境に応じて調整が必要）
        commands.append(f"# java -jar {program}.jar {parm}")
        commands.append("# Manual conversion required for COBOL programs")
        
        return commands
    
    def _convert_db2_step(self, step: Dict[str, Any]) -> List[str]:
        """DB2ステップを変換"""
        commands = []
        
        program = step.get('program', '')
        
        commands.append(f"# DB2 program: {program}")
        commands.append("# Manual conversion required for DB2 programs")
        commands.append("# Consider using JDBC or JPA for database access")
        
        return commands
    
    def _convert_general_step(self, step: Dict[str, Any]) -> List[str]:
        """一般的なステップを変換"""
        commands = []
        
        program = step.get('program', '')
        
        commands.append(f"# General program: {program}")
        commands.append("# Manual conversion required")
        
        return commands
    
    def _generate_conversion_report(self, output_path: Path) -> None:
        """変換レポートを生成"""
        table = Table(title="JCL Conversion Summary")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="magenta")
        
        total_jobs = len(self.jobs)
        total_steps = sum(len(job.steps) for job in self.jobs)
        total_scripts = len(self.scripts)
        avg_runtime = sum(job.estimated_runtime for job in self.jobs) / total_jobs if total_jobs > 0 else 0
        
        table.add_row("Total Jobs", str(total_jobs))
        table.add_row("Total Steps", str(total_steps))
        table.add_row("Converted Scripts", str(total_scripts))
        table.add_row("Average Runtime (min)", f"{avg_runtime:.1f}")
        
        console.print(table)
        
        # JSONファイルとして保存
        conversion_data = {
            'total_jobs': total_jobs,
            'total_steps': total_steps,
            'converted_scripts': total_scripts,
            'average_runtime': avg_runtime,
            'conversion_date': datetime.now().isoformat(),
            'jobs': [asdict(job) for job in self.jobs],
            'scripts': [asdict(script) for script in self.scripts]
        }
        
        with open(output_path / 'conversion_report.json', 'w', encoding='utf-8') as f:
            json.dump(conversion_data, f, indent=2, ensure_ascii=False)
    
    def _generate_docker_compose(self, output_path: Path) -> None:
        """Docker Composeファイルを生成"""
        compose_content = [
            "version: '3.8'",
            "",
            "services:",
            "  # JCL Job Runner",
            "  jcl-runner:",
            "    image: openjdk:17-jre-slim",
            "    container_name: jcl-job-runner",
            "    volumes:",
            "      - ./scripts:/app/scripts",
            "      - ./data:/app/data",
            "      - ./logs:/app/logs",
            "    working_dir: /app",
            "    command: tail -f /dev/null",
            "",
            "  # Database for migrated applications",
            "  db2:",
            "    image: ibmcom/db2:11.5.8.0",
            "    container_name: jcl-db2",
            "    environment:",
            "      - DB2INST1_PASSWORD=password",
            "      - DBNAME=JCLMIGRATION",
            "    ports:",
            "      - \"50000:50000\"",
            "",
            "volumes:",
            "  jcl_data:",
            "  jcl_logs:"
        ]
        
        with open(output_path / 'docker-compose.yml', 'w', encoding='utf-8') as f:
            f.write('\n'.join(compose_content))

def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='JCL to Shell Script Converter')
    parser.add_argument('--input', required=True, help='Input directory containing JCL files')
    parser.add_argument('--output', required=True, help='Output directory for shell scripts')
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    console.print(Panel.fit(
        "[bold blue]JCL Converter[/bold blue]\n"
        "IBM Mainframe JCL to Shell Script Conversion Tool",
        border_style="blue"
    ))
    
    try:
        converter = JclConverter(args.config)
        converter.convert_directory(args.input, args.output)
        
        console.print(f"\n[bold green]Conversion completed![/bold green]")
        console.print(f"Shell scripts generated in: {args.output}")
        
    except Exception as e:
        console.print(f"[bold red]Error: {e}[/bold red]")
        sys.exit(1)

if __name__ == '__main__':
    main() 