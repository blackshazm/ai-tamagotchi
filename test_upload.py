#!/usr/bin/env python3
import requests
import sys

def test_upload(filename):
    url = "http://127.0.0.1:8001/upload"
    
    try:
        with open(filename, 'rb') as f:
            files = {'file': (filename, f, 'text/plain')}
            response = requests.post(url, files=files)
            
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        return response.status_code == 200
        
    except Exception as e:
        print(f"Erro: {e}")
        return False

def test_ask(question):
    url = f"http://127.0.0.1:8001/ask"
    params = {'question': question}
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        return response.status_code == 200
        
    except Exception as e:
        print(f"Erro: {e}")
        return False

if __name__ == "__main__":
    print("=== Teste de Upload ===")
    success = test_upload("test_document.txt")
    
    if success:
        print("\n=== Teste de Pergunta ===")
        test_ask("O que você sabe sobre o teste de documento PDF?")
    
    print(f"\nTeste {'PASSOU' if success else 'FALHOU'}")