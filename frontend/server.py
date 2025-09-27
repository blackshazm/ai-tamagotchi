#!/usr/bin/env python3
"""
Servidor simples para servir a interface web do Tamagotchi IA
"""

import http.server
import socketserver
import os
import sys
from pathlib import Path

class TamagotchiHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Handler customizado para servir arquivos estáticos"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(Path(__file__).parent), **kwargs)
    
    def end_headers(self):
        # Adicionar headers CORS para permitir requisições do frontend
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        # Responder a requisições OPTIONS para CORS
        self.send_response(200)
        self.end_headers()
    
    def log_message(self, format, *args):
        # Log customizado
        print(f"[{self.log_date_time_string()}] {format % args}")

def start_server(port=8080):
    """Inicia o servidor web"""
    
    # Verificar se a porta está disponível
    try:
        with socketserver.TCPServer(("", port), TamagotchiHTTPRequestHandler) as httpd:
            print(f"🚀 Servidor Tamagotchi IA iniciado!")
            print(f"📱 Interface disponível em: http://localhost:{port}")
            print(f"🔗 Backend API em: http://localhost:8000")
            print(f"💬 LobeChat em: http://localhost:3010")
            print(f"\n✨ Pressione Ctrl+C para parar o servidor\n")
            
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print(f"\n🛑 Servidor parado pelo usuário")
                httpd.shutdown()
                
    except OSError as e:
        if e.errno == 10048:  # Porta já em uso no Windows
            print(f"❌ Erro: Porta {port} já está em uso!")
            print(f"💡 Tente usar uma porta diferente ou pare o processo que está usando a porta {port}")
            return False
        else:
            print(f"❌ Erro ao iniciar servidor: {e}")
            return False
    
    return True

def main():
    """Função principal"""
    
    # Verificar se estamos no diretório correto
    current_dir = Path(__file__).parent
    html_file = current_dir / "index.html"
    
    if not html_file.exists():
        print("❌ Erro: Arquivo index.html não encontrado!")
        print(f"📁 Diretório atual: {current_dir}")
        sys.exit(1)
    
    # Porta padrão
    port = 8080
    
    # Verificar argumentos da linha de comando
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("❌ Erro: Porta deve ser um número!")
            sys.exit(1)
    
    # Iniciar servidor
    success = start_server(port)
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()