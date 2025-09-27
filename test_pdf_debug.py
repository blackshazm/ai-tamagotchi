#!/usr/bin/env python3
import requests
import os
from PyPDF2 import PdfReader

def test_pdf_locally(pdf_path):
    """Testa se conseguimos ler o PDF localmente"""
    try:
        print(f"🔍 Testando PDF localmente: {pdf_path}")
        with open(pdf_path, 'rb') as file:
            pdf_reader = PdfReader(file)
            text = ""
            for i, page in enumerate(pdf_reader.pages):
                page_text = page.extract_text()
                text += page_text
                print(f"  Página {i+1}: {len(page_text)} caracteres")
            
            print(f"  Total de texto extraído: {len(text)} caracteres")
            if len(text) > 0:
                print(f"  Primeiros 200 caracteres: {text[:200]}")
                return True, text
            else:
                print("  ⚠️ Nenhum texto extraído do PDF")
                return False, ""
                
    except Exception as e:
        print(f"  ❌ Erro ao ler PDF: {e}")
        return False, ""

def test_pdf_upload(pdf_path):
    """Testa upload do PDF via API"""
    try:
        print(f"📤 Testando upload via API: {pdf_path}")
        url = "http://127.0.0.1:8001/upload"
        
        with open(pdf_path, 'rb') as f:
            files = {'file': (os.path.basename(pdf_path), f, 'application/pdf')}
            response = requests.post(url, files=files)
            
        print(f"  Status Code: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"  Response: {result}")
            return True, result
        else:
            print(f"  ❌ Erro: {response.text}")
            return False, None
            
    except Exception as e:
        print(f"  ❌ Erro no upload: {e}")
        return False, None

def test_ask_about_pdf(question):
    """Testa pergunta sobre o PDF"""
    try:
        print(f"❓ Testando pergunta: {question}")
        url = "http://127.0.0.1:8001/ask"
        params = {'question': question}
        
        response = requests.get(url, params=params)
        print(f"  Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"  Resposta: {result.get('answer', 'Sem resposta')[:200]}...")
            return True
        else:
            print(f"  ❌ Erro: {response.text}")
            return False
            
    except Exception as e:
        print(f"  ❌ Erro na pergunta: {e}")
        return False

if __name__ == "__main__":
    # Procurar PDFs no diretório
    pdf_files = []
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.pdf'):
                pdf_files.append(os.path.join(root, file))
    
    if not pdf_files:
        print("❌ Nenhum arquivo PDF encontrado")
        exit(1)
    
    print(f"📁 Encontrados {len(pdf_files)} arquivos PDF")
    
    # Testar o primeiro PDF encontrado
    pdf_path = pdf_files[0]
    print(f"\n🧪 Testando com: {pdf_path}")
    
    # Teste 1: Leitura local
    local_success, text = test_pdf_locally(pdf_path)
    
    if local_success:
        # Teste 2: Upload via API
        upload_success, result = test_pdf_upload(pdf_path)
        
        if upload_success:
            # Teste 3: Pergunta sobre o conteúdo
            test_ask_about_pdf("O que você pode me dizer sobre este documento?")
        else:
            print("❌ Upload falhou, não testando perguntas")
    else:
        print("❌ Leitura local falhou, PDF pode estar corrompido")
    
    print("\n" + "="*50)
    print("RESUMO DOS TESTES:")
    print(f"✅ Leitura local: {'SIM' if local_success else 'NÃO'}")
    if local_success:
        print(f"✅ Upload API: {'SIM' if upload_success else 'NÃO'}")