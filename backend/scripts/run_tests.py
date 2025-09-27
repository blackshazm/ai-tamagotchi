#!/usr/bin/env python3
import subprocess
import sys

def run_tests():
    """Executa todos os testes"""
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
