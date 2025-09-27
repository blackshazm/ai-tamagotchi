import os
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from PyPDF2 import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.llms import Ollama
import sqlite3
import json
from datetime import datetime
import uvicorn

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar Ollama
llm = Ollama(base_url="http://localhost:11434", model="artifish/llama3.2-uncensored:latest")
embeddings = OllamaEmbeddings(base_url="http://localhost:11434", model="nomic-embed-text")

@app.get("/")
async def root():
    return {"message": "Tamagotchi-IA Backend is running"}

@app.get("/web")
async def web_interface():
    from fastapi.responses import FileResponse
    return FileResponse("tamagotchi_web.html")

# Removido on_event startup - usar init_vectorstore() quando necessário

# Variáveis globais
vectorstore = None

def init_vectorstore():
    global vectorstore
    if os.path.exists("./faiss_index"):
        try:
            vectorstore = FAISS.load_local("./faiss_index", embeddings, allow_dangerous_deserialization=True)
            print("✅ FAISS index carregado com sucesso!")
        except Exception as e:
            print(f"❌ Erro ao carregar FAISS index: {e}")
            vectorstore = None
    else:
        print("📁 Nenhum índice FAISS encontrado. Será criado após o primeiro upload.")
        vectorstore = None

# Inicializar vectorstore na inicialização
init_vectorstore()

# Banco de dados para perfil e estado
conn = sqlite3.connect('tamagotchi.db')
conn.execute('''CREATE TABLE IF NOT EXISTS profile (
    id INTEGER PRIMARY KEY,
    key TEXT UNIQUE,
    value TEXT
)''')
conn.execute('''CREATE TABLE IF NOT EXISTS state (
    id INTEGER PRIMARY KEY,
    key TEXT UNIQUE,
    value TEXT
)''')
conn.commit()

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    global vectorstore
    try:
        # Extrair texto do PDF
        pdf_data = await file.read()
        
        if file.filename.endswith('.pdf'):
            import io
            pdf_reader = PdfReader(io.BytesIO(pdf_data))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
        else:
            # Para arquivos de texto - tentar diferentes codificações
            try:
                text = pdf_data.decode('utf-8')
            except UnicodeDecodeError:
                try:
                    text = pdf_data.decode('latin-1')
                except UnicodeDecodeError:
                    try:
                        text = pdf_data.decode('cp1252')
                    except UnicodeDecodeError:
                        # Como último recurso, ignorar caracteres problemáticos
                        text = pdf_data.decode('utf-8', errors='ignore')
        
        # Dividir texto em chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = text_splitter.split_text(text)
        
        # Criar ou atualizar vectorstore
        if vectorstore is None:
            vectorstore = FAISS.from_texts(chunks, embeddings)
            print(f"✅ Novo FAISS index criado com {len(chunks)} chunks")
        else:
            # Adicionar novos chunks ao vectorstore existente
            new_vectorstore = FAISS.from_texts(chunks, embeddings)
            vectorstore.merge_from(new_vectorstore)
            print(f"✅ Adicionados {len(chunks)} chunks ao FAISS index existente")
        
        # Salvar vectorstore
        vectorstore.save_local("./faiss_index")
        
        # Também manter em memória para compatibilidade
        if not hasattr(app.state, 'documents'):
            app.state.documents = []
        
        app.state.documents.append({
            'filename': file.filename,
            'content': text,
            'upload_time': datetime.now().isoformat()
        })
        
        return {
            "message": f"Documento {file.filename} processado com sucesso!", 
            "chunks": len(chunks),
            "total_docs": len(app.state.documents) if hasattr(app.state, 'documents') else 1,
            "status": "success"
        }
    
    except Exception as e:
        return {"message": f"Erro ao processar documento: {str(e)}", "status": "error"}

@app.get("/ask")
async def ask_question(question: str):
    global vectorstore, llm
    try:
        # Buscar contexto relevante usando FAISS
        context = ""
        if vectorstore is not None:
            try:
                # Buscar documentos similares
                docs = vectorstore.similarity_search(question, k=3)
                context = "\n".join([doc.page_content for doc in docs])
                print(f"🔍 Encontrados {len(docs)} chunks relevantes no FAISS")
            except Exception as e:
                print(f"❌ Erro na busca FAISS: {e}")
                context = ""
        
        # Fallback: buscar nos documentos em memória
        if not context and hasattr(app.state, 'documents') and app.state.documents:
            for doc in app.state.documents:
                if any(word.lower() in doc['content'].lower() for word in question.split()):
                    context += f"Documento {doc['filename']}: {doc['content'][:500]}...\n"
        
        # Obter estado atual
        state = dict(conn.execute('SELECT key, value FROM state').fetchall())
        profile = dict(conn.execute('SELECT key, value FROM profile').fetchall())
        
        # Construir prompt para o Tamagotchi-IA
        system_prompt = f"""Você é o Tamagotchi-IA, um assistente pessoal digital carinhoso e inteligente.

ESTADO ATUAL:
- Energia: {state.get('energia', '5')}/10
- Foco: {state.get('foco', '5')}/10  
- Humor: {state.get('humor', '5')}/10

PERFIL DO USUÁRIO:
- Nome: {profile.get('nome', 'Usuário')}
- Interesses: {profile.get('interesses', 'Não definido')}

CONTEXTO DOS DOCUMENTOS:
{context if context else "Nenhum documento relevante encontrado."}

INSTRUÇÕES:
- Responda de forma amigável e carinhosa, como um Tamagotchi
- Use emojis para expressar emoções
- Se houver contexto dos documentos, use essas informações
- Mantenha respostas concisas mas informativas
- Demonstre que você está evoluindo com as interações

PERGUNTA: {question}"""

        # Gerar resposta usando Ollama
        try:
            response = llm.invoke(system_prompt)
            print(f"🤖 Resposta gerada pelo artifish/llama3.2-uncensored")
        except Exception as e:
            print(f"❌ Erro no Ollama: {e}")
            # Fallback para resposta simulada
            response = generate_smart_response(question, context, state, profile)
        
        # Atualizar estado (simular evolução)
        update_tamagotchi_state(question, state)
        
        return {"answer": response}
    
    except Exception as e:
        return {"answer": f"Desculpe, ocorreu um erro: {str(e)}"}

def generate_smart_response(question, context, state, profile):
    """Gera uma resposta inteligente baseada na pergunta e contexto"""
    question_lower = question.lower()
    
    # Respostas baseadas em contexto de documentos
    if context:
        if "tamagotchi" in question_lower:
            return f"🐾 Baseado nos documentos carregados, posso te dizer que o Tamagotchi-IA é um assistente pessoal inteligente com interface moderna e funcionalidades avançadas de IA. {context[:200]}..."
        elif "funcionalidade" in question_lower or "função" in question_lower:
            return f"📋 Segundo os documentos, as principais funcionalidades incluem upload de PDFs, chat interativo, processamento de linguagem natural e interface responsiva. {context[:200]}..."
        else:
            return f"📄 Encontrei informações relevantes nos documentos: {context[:300]}... Como posso ajudar mais?"
    
    # Respostas gerais do Tamagotchi-IA
    if "olá" in question_lower or "oi" in question_lower:
        return f"🐾 Olá! Eu sou o Tamagotchi-IA, seu companheiro digital! Estou me sentindo {state.get('humor', 'feliz')} hoje. Como posso ajudá-lo?"
    elif "como você está" in question_lower:
        return f"😊 Estou ótimo! Minha energia está {state.get('energia', 'alta')}, meu foco está {state.get('foco', 'alto')} e meu humor está {state.get('humor', 'bom')}!"
    elif "nome" in question_lower:
        return "🐾 Meu nome é Tamagotchi-IA! Sou seu assistente pessoal digital inteligente."
    elif "ajuda" in question_lower or "help" in question_lower:
        return "🤝 Posso ajudá-lo de várias formas: processar documentos PDF, responder perguntas, conversar e aprender com você! Faça upload de um documento ou me faça uma pergunta!"
    elif "obrigado" in question_lower or "obrigada" in question_lower:
        return "😊 De nada! Fico feliz em ajudar! É sempre um prazer conversar com você!"
    else:
        return f"🤔 Interessante pergunta! Embora eu não tenha documentos específicos sobre isso, posso dizer que estou aqui para ajudar. Que tal fazer upload de um documento para eu aprender mais?"

def update_tamagotchi_state(question, current_state):
    """Atualiza o estado do Tamagotchi baseado na interação"""
    try:
        # Perguntas complexas aumentam foco
        if len(question) > 50:
            foco = min(int(current_state.get('foco', 5)) + 1, 10)
            conn.execute('INSERT OR REPLACE INTO state (key, value) VALUES (?, ?)', ('foco', str(foco)))
        
        # Interações frequentes aumentam energia
        energia = min(int(current_state.get('energia', 5)) + 1, 10)
        conn.execute('INSERT OR REPLACE INTO state (key, value) VALUES (?, ?)', ('energia', str(energia)))
        
        # Humor melhora com interações positivas
        if any(word in question.lower() for word in ['obrigado', 'obrigada', 'bom', 'ótimo', 'legal']):
            humor = min(int(current_state.get('humor', 5)) + 1, 10)
            conn.execute('INSERT OR REPLACE INTO state (key, value) VALUES (?, ?)', ('humor', str(humor)))
        
        conn.commit()
    except:
        pass  # Falha silenciosa para não quebrar o sistema

@app.get("/status")
async def get_status():
    state = dict(conn.execute('SELECT key, value FROM state').fetchall())
    return state

@app.post("/update_profile")
async def update_profile(key: str, value: str):
    conn.execute('INSERT OR REPLACE INTO profile (key, value) VALUES (?, ?)', (key, value))
    conn.commit()
    return {"message": "Profile updated"}

@app.post("/update_state")
async def update_state(key: str, value: str):
    conn.execute('INSERT OR REPLACE INTO state (key, value) VALUES (?, ?)', (key, value))
    conn.commit()
    return {"message": "State updated"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)