import requests

# Testar endpoint /status
try:
    response = requests.get("http://localhost:8000/status")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"Error: {e}")

# Testar endpoint /ask sem documentos
try:
    response = requests.get("http://localhost:8000/ask?question=Olá")
    print(f"Ask Status: {response.status_code}")
    print(f"Ask Response: {response.json()}")
except Exception as e:
    print(f"Ask Error: {e}")