#!/usr/bin/env python3
"""
Script de configuração do ambiente de desenvolvimento para AI-Tamago
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import sqlite3
import asyncio
from typing import List, Optional

# Adicionar o diretório raiz ao path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.database_schema import AITamagoDatabase, init_ai_tamago_database
from app.core.migrations import AITamagoMigrationManager


class DevEnvironmentSetup:
    """Configurador do ambiente de desenvolvimento"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.backend_root = self.project_root
        self.data_dir = self.project_root / "data"
        self.logs_dir = self.project_root / "logs"
        
    def create_directories(self) -> None:
        """Cria diretórios necessários"""
        print("📁 Criando diretórios necessários...")
        
        directories = [
            self.data_dir,
            self.data_dir / "chromadb",
            self.data_dir / "backups",
            self.logs_dir,
            self.project_root / "tests" / "temp",
            self.project_root / "docs",
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            print(f"   ✓ {directory}")
    
    def setup_environment_file(self) -> None:
        """Configura arquivo .env"""
        print("🔧 Configurando arquivo .env...")
        
        env_file = self.backend_root / ".env"
        env_example = self.backend_root / ".env.example"
        
        if not env_file.exists() and env_example.exists():
            shutil.copy(env_example, env_file)
            print("   ✓ Arquivo .env criado a partir do .env.example")
        elif env_file.exists():
            print("   ✓ Arquivo .env já existe")
        else:
            print("   ⚠️  Arquivo .env.example não encontrado")
    
    def install_dependencies(self) -> None:
        """Instala dependências Python"""
        print("📦 Instalando dependências...")
        
        requirements_file = self.backend_root / "requirements.txt"
        
        if requirements_file.exists():
            try:
                subprocess.run([
                    sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
                ], check=True)
                print("   ✓ Dependências instaladas com sucesso")
            except subprocess.CalledProcessError as e:
                print(f"   ❌ Erro ao instalar dependências: {e}")
                return False
        else:
            print("   ⚠️  Arquivo requirements.txt não encontrado")
            return False
        
        return True
    
    def setup_database(self) -> None:
        """Configura base de dados"""
        print("🗄️  Configurando base de dados...")
        
        try:
            # Criar base de dados SQLite
            db_path = self.data_dir / "ai_tamago.db"
            
            # Usar a função de inicialização fornecida
            asyncio.run(init_ai_tamago_database())
            
            print("   ✓ Base de dados configurada com sucesso")
            
        except Exception as e:
            print(f"   ❌ Erro ao configurar base de dados: {e}")
    
    def run_migrations(self) -> None:
        """Executa migrações"""
        print("🔄 Executando migrações...")
        
        try:
            db_path = self.data_dir / "ai_tamago.db"
            migration_manager = AITamagoMigrationManager(str(db_path))
            
            # Executar migrações de forma síncrona
            asyncio.run(self._run_migrations_async(migration_manager))
            
            print("   ✓ Migrações executadas com sucesso")
            
        except Exception as e:
            print(f"   ❌ Erro ao executar migrações: {e}")
    
    async def _run_migrations_async(self, migration_manager: AITamagoMigrationManager) -> None:
        """Execução assíncrona das migrações"""
        await migration_manager.run_full_migration()
    
    def download_nltk_data(self) -> None:
        """Baixa dados necessários do NLTK"""
        print("📚 Baixando dados do NLTK...")
        
        try:
            import nltk
            
            # Dados necessários para análise de sentimentos
            nltk_data = [
                'punkt',
                'vader_lexicon',
                'stopwords',
                'wordnet',
                'averaged_perceptron_tagger'
            ]
            
            for data in nltk_data:
                try:
                    nltk.download(data, quiet=True)
                    print(f"   ✓ {data}")
                except Exception as e:
                    print(f"   ⚠️  Erro ao baixar {data}: {e}")
                    
        except ImportError:
            print("   ⚠️  NLTK não instalado, pulando download de dados")
    
    def setup_git_hooks(self) -> None:
        """Configura git hooks para desenvolvimento"""
        print("🔗 Configurando git hooks...")
        
        git_dir = self.project_root / ".git"
        if not git_dir.exists():
            print("   ⚠️  Repositório git não encontrado")
            return
        
        hooks_dir = git_dir / "hooks"
        hooks_dir.mkdir(exist_ok=True)
        
        # Pre-commit hook
        pre_commit_hook = hooks_dir / "pre-commit"
        pre_commit_content = """#!/bin/sh
# Pre-commit hook para AI-Tamago

echo "🔍 Executando verificações pre-commit..."

# Executar testes
echo "🧪 Executando testes..."
python -m pytest tests/ -x --tb=short

if [ $? -ne 0 ]; then
    echo "❌ Testes falharam. Commit cancelado."
    exit 1
fi

# Verificar formatação com black
echo "🎨 Verificando formatação..."
python -m black --check app/ tests/

if [ $? -ne 0 ]; then
    echo "❌ Código não formatado. Execute: python -m black app/ tests/"
    exit 1
fi

# Verificar linting com flake8
echo "🔍 Verificando linting..."
python -m flake8 app/ tests/

if [ $? -ne 0 ]; then
    echo "❌ Problemas de linting encontrados."
    exit 1
fi

echo "✅ Todas as verificações passaram!"
"""
        
        with open(pre_commit_hook, 'w') as f:
            f.write(pre_commit_content)
        
        # Tornar executável (no Windows isso pode não funcionar)
        try:
            os.chmod(pre_commit_hook, 0o755)
        except:
            pass
        
        print("   ✓ Git hooks configurados")
    
    def create_development_scripts(self) -> None:
        """Cria scripts úteis para desenvolvimento"""
        print("📝 Criando scripts de desenvolvimento...")
        
        scripts_dir = self.project_root / "scripts"
        scripts_dir.mkdir(exist_ok=True)
        
        # Script para executar testes
        test_script = scripts_dir / "run_tests.py"
        test_content = """#!/usr/bin/env python3
import subprocess
import sys

def run_tests():
    \"\"\"Executa todos os testes\"\"\"
    commands = [
        ["python", "-m", "pytest", "tests/", "-v"],
        ["python", "-m", "pytest", "tests/", "--cov=app", "--cov-report=html"],
    ]
    
    for cmd in commands:
        print(f"Executando: {' '.join(cmd)}")
        result = subprocess.run(cmd)
        if result.returncode != 0:
            sys.exit(result.returncode)

if __name__ == "__main__":
    run_tests()
"""
        
        with open(test_script, 'w') as f:
            f.write(test_content)
        
        # Script para formatar código
        format_script = scripts_dir / "format_code.py"
        format_content = """#!/usr/bin/env python3
import subprocess

def format_code():
    \"\"\"Formata código com black\"\"\"
    subprocess.run(["python", "-m", "black", "app/", "tests/", "scripts/"])
    subprocess.run(["python", "-m", "isort", "app/", "tests/", "scripts/"])

if __name__ == "__main__":
    format_code()
"""
        
        with open(format_script, 'w') as f:
            f.write(format_content)
        
        print("   ✓ Scripts de desenvolvimento criados")
    
    def verify_setup(self) -> bool:
        """Verifica se a configuração está correta"""
        print("✅ Verificando configuração...")
        
        checks = [
            (self.data_dir.exists(), "Diretório de dados"),
            (self.logs_dir.exists(), "Diretório de logs"),
            ((self.backend_root / ".env").exists(), "Arquivo .env"),
            ((self.data_dir / "ai_tamago.db").exists(), "Base de dados"),
        ]
        
        all_good = True
        for check, description in checks:
            if check:
                print(f"   ✓ {description}")
            else:
                print(f"   ❌ {description}")
                all_good = False
        
        return all_good
    
    def run_setup(self) -> None:
        """Executa configuração completa"""
        print("🚀 Configurando ambiente de desenvolvimento AI-Tamago...\n")
        
        steps = [
            ("Criando diretórios", self.create_directories),
            ("Configurando .env", self.setup_environment_file),
            ("Instalando dependências", self.install_dependencies),
            ("Configurando base de dados", self.setup_database),
            ("Executando migrações", self.run_migrations),
            ("Baixando dados NLTK", self.download_nltk_data),
            ("Configurando git hooks", self.setup_git_hooks),
            ("Criando scripts", self.create_development_scripts),
        ]
        
        for step_name, step_func in steps:
            try:
                step_func()
                print()
            except Exception as e:
                print(f"❌ Erro em '{step_name}': {e}\n")
        
        # Verificação final
        if self.verify_setup():
            print("🎉 Ambiente de desenvolvimento configurado com sucesso!")
            print("\n📋 Próximos passos:")
            print("   1. Revisar e ajustar o arquivo .env")
            print("   2. Executar: python -m pytest tests/")
            print("   3. Iniciar o servidor: uvicorn app.main:app --reload")
        else:
            print("⚠️  Configuração incompleta. Verifique os erros acima.")


if __name__ == "__main__":
    setup = DevEnvironmentSetup()
    setup.run_setup()