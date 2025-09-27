#!/usr/bin/env python3
import subprocess

def format_code():
    """Formata código com black"""
    subprocess.run(["python", "-m", "black", "app/", "tests/", "scripts/"])
    subprocess.run(["python", "-m", "isort", "app/", "tests/", "scripts/"])

if __name__ == "__main__":
    format_code()
