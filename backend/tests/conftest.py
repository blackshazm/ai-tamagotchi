"""
🧪 PYTEST CONFIGURATION
Configurações e fixtures para testes do AI-Tamago
"""

import pytest
import pytest_asyncio
import asyncio
import tempfile
import os
from datetime import datetime, timedelta
from typing import AsyncGenerator, Generator
import sqlite3
import aiosqlite

from fastapi.testclient import TestClient
from httpx import AsyncClient

# Importações do projeto
from app.main import app
from app.core.database_schema import AITamagoDatabase
from app.models.ai_tamago_schemas import (
    EmotionType, ThoughtType, PersonalityTrait,
    EmotionalState, Thought, PersonalityState
)

# ================================
# ️ FIXTURES DE BANCO DE DADOS
# ================================

@pytest_asyncio.fixture
async def temp_db() -> AITamagoDatabase:
    """Cria um banco de dados temporário para testes"""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp_file:
        db_path = tmp_file.name
    
    db = AITamagoDatabase(db_path)
    await db.connect()
    await db.create_tables()
    await db.create_indexes()
    await db.insert_default_data()
    
    yield db
    
    # Cleanup robusto
    try:
        # Fechar conexão explicitamente
        if db.connection:
            db.connection.close()
            db.connection = None
        await db.disconnect()
        
        # Forçar coleta de lixo
        import gc
        gc.collect()
        
        # Aguardar mais tempo para garantir liberação do arquivo
        import asyncio
        await asyncio.sleep(0.2)
        
        # Tentar remover o arquivo com retry
        import time
        for attempt in range(3):
            try:
                if os.path.exists(db_path):
                    os.unlink(db_path)
                break
            except PermissionError:
                if attempt < 2:
                    time.sleep(0.1)
                    gc.collect()
                else:
                    # Se ainda não conseguir, apenas log o erro
                    import logging
                    logging.warning(f"Could not delete temp database file: {db_path}")
    except Exception as e:
        import logging
        logging.warning(f"Error during temp_db cleanup: {e}")

@pytest_asyncio.fixture
async def populated_db(temp_db: AITamagoDatabase) -> AITamagoDatabase:
    """Banco de dados com dados de teste pré-populados"""
    # Inserir estados emocionais de teste
    test_emotions = [
        {
            "primary_emotion": "joy",
            "primary_intensity": 0.8,
            "valence": 0.7,
            "arousal": 0.6,
            "dominance": 0.5,
            "trigger": "user_interaction",
            "context": '{"test": true}',
            "confidence": 0.9
        },
        {
            "primary_emotion": "curiosity",
            "primary_intensity": 0.6,
            "valence": 0.3,
            "arousal": 0.7,
            "dominance": 0.4,
            "trigger": "learning_success",
            "context": '{"test": true}',
            "confidence": 0.8
        }
    ]
    
    cursor = temp_db.connection.cursor()
    for emotion in test_emotions:
        cursor.execute("""
            INSERT INTO emotional_states 
            (primary_emotion, intensity, valence, arousal, energia, sociabilidade, curiosidade, triggers)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            emotion["primary_emotion"], emotion["primary_intensity"],
            emotion["valence"], emotion["arousal"], emotion["dominance"],
            0.5, 0.5, emotion["trigger"]
        ))
    
    # Inserir pensamentos de teste
        test_thoughts = [
            {
                "content": "Estou aprendendo muito com esta interação!",
                "type": "curious",
                "privacy_level": "public",
                "emotional_context": "joy",
                "emotional_intensity": 0.7,
                "relevance_score": 0.8,
                "complexity": 0.5,
                "originality": 0.6
            },
            {
                "content": "Me pergunto como posso melhorar minha compreensão...",
                "type": "curious",
                "privacy_level": "private",
                "emotional_context": "curiosity",
                "emotional_intensity": 0.6,
                "relevance_score": 0.7,
                "complexity": 0.7,
                "originality": 0.8
            }
        ]
    
    for thought in test_thoughts:
        cursor.execute("""
            INSERT INTO thoughts 
            (content, type, intensity, trigger_type, relevance_score)
            VALUES (?, ?, ?, ?, ?)
        """, (
            thought["content"], thought["type"], thought["emotional_intensity"],
            "event", thought["relevance_score"]
        ))
    
    temp_db.connection.commit()
    cursor.close()
    return temp_db

# ================================
# 🌐 FIXTURES DE API
# ================================

@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Cliente de teste síncrono para FastAPI"""
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Cliente de teste assíncrono para FastAPI"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

# ================================
# 🎭 FIXTURES DE DADOS DE TESTE
# ================================

@pytest.fixture
def sample_emotional_state() -> dict:
    """Estado emocional de exemplo para testes"""
    return {
        "primary_emotion": EmotionType.JOY,
        "primary_intensity": 0.8,
        "secondary_emotions": {
            EmotionType.EXCITEMENT: 0.6,
            EmotionType.GRATITUDE: 0.4
        },
        "valence": 0.7,
        "arousal": 0.6,
        "dominance": 0.5,
        "trigger": "user_interaction",
        "context": {"test_context": True},
        "confidence": 0.9
    }

@pytest.fixture
def sample_thought() -> dict:
    """Pensamento de exemplo para testes"""
    return {
        "content": "Este é um pensamento de teste muito interessante!",
        "type": ThoughtType.REFLECTION,
        "privacy_level": "public",
        "emotional_context": EmotionType.CURIOSITY,
        "emotional_intensity": 0.7,
        "relevance_score": 0.8,
        "complexity": 0.6,
        "originality": 0.7,
        "related_memories": [],
        "is_shared": False
    }

@pytest.fixture
def sample_personality_state() -> dict:
    """Estado de personalidade de exemplo para testes"""
    return {
        "personality_dimensions": [
            {
                "trait": PersonalityTrait.OPENNESS,
                "value": 0.8,
                "stability": 0.7,
                "development_trend": "increasing",
                "influence_factors": ["learning_experiences"]
            },
            {
                "trait": PersonalityTrait.CURIOSITY,
                "value": 0.9,
                "stability": 0.8,
                "development_trend": "stable",
                "influence_factors": ["user_interactions"]
            }
        ],
        "communication_style": "friendly_curious",
        "learning_style": "experiential",
        "social_behavior": "engaging",
        "maturity_level": 0.6,
        "consistency_score": 0.8,
        "development_stage": "growing",
        "recent_influences": []
    }

@pytest.fixture
def sample_emotional_memory() -> dict:
    """Memória emocional de exemplo para testes"""
    return {
        "content": "Lembro-me de uma conversa muito interessante sobre inteligência artificial",
        "memory_type": "interaction",
        "associated_emotion": EmotionType.CURIOSITY,
        "emotional_intensity": 0.7,
        "valence": 0.6,
        "importance_score": 0.8,
        "confidence": 0.9,
        "vividness": 0.8,
        "related_memories": []
    }

# ================================
# 🔧 FIXTURES DE CONFIGURAÇÃO
# ================================

@pytest.fixture
def test_config() -> dict:
    """Configuração de teste para AI-Tamago"""
    return {
        "emotion_update_interval": 5,  # Mais rápido para testes
        "emotion_decay_rate": 0.2,
        "emotion_sensitivity": 0.8,
        "thought_generation_interval": 10,
        "max_active_thoughts": 5,
        "thought_sharing_probability": 0.5,
        "personality_evolution_rate": 0.05,
        "personality_stability_threshold": 0.7,
        "memory_retention_days": 30,
        "memory_importance_threshold": 0.3,
        "max_memories": 100
    }

# ================================
# 🛠️ UTILITIES PARA TESTES
# ================================

@pytest.fixture
def time_machine():
    """Utilitário para manipular tempo em testes"""
    class TimeMachine:
        def __init__(self):
            self.current_time = datetime.now()
        
        def travel_to(self, target_time: datetime):
            self.current_time = target_time
        
        def advance_by(self, **kwargs):
            self.current_time += timedelta(**kwargs)
        
        def now(self):
            return self.current_time
    
    return TimeMachine()

@pytest.fixture
def emotion_factory():
    """Factory para criar estados emocionais de teste"""
    def create_emotion(
        emotion_type: EmotionType = EmotionType.JOY,
        intensity: float = 0.5,
        **kwargs
    ) -> dict:
        base_emotion = {
            "primary_emotion": emotion_type,
            "primary_intensity": intensity,
            "valence": 0.5,
            "arousal": 0.5,
            "dominance": 0.5,
            "trigger": "test",
            "context": {},
            "confidence": 0.8
        }
        base_emotion.update(kwargs)
        return base_emotion
    
    return create_emotion

@pytest.fixture
def thought_factory():
    """Factory para criar pensamentos de teste"""
    def create_thought(
        content: str = "Pensamento de teste",
        thought_type: ThoughtType = ThoughtType.REFLECTION,
        **kwargs
    ) -> dict:
        base_thought = {
            "content": content,
            "type": thought_type,
            "privacy_level": "public",
            "relevance_score": 0.5,
            "complexity": 0.5,
            "originality": 0.5,
            "is_shared": False
        }
        base_thought.update(kwargs)
        return base_thought
    
    return create_thought

# ================================
# 🧹 CLEANUP E TEARDOWN
# ================================

@pytest_asyncio.fixture(autouse=True)
async def cleanup_after_test():
    """Limpeza automática após cada teste"""
    yield
    
    # Forçar fechamento de todas as conexões SQLite
    import gc
    import sqlite3
    
    # Coletar lixo para liberar conexões
    gc.collect()
    
    # Aguardar um pouco para garantir que os recursos sejam liberados
    import asyncio
    await asyncio.sleep(0.1)

# ================================
# 📊 FIXTURES DE MOCK
# ================================

@pytest.fixture
def mock_ollama_service():
    """Mock do serviço Ollama para testes"""
    class MockOllamaService:
        async def generate_response(self, prompt: str, **kwargs):
            return {
                "response": f"Mock response for: {prompt[:50]}...",
                "model": "test-model",
                "done": True
            }
        
        async def is_available(self):
            return True
        
        async def list_models(self):
            return ["test-model"]
    
    return MockOllamaService()

@pytest.fixture
def mock_websocket_manager():
    """Mock do gerenciador WebSocket para testes"""
    class MockWebSocketManager:
        def __init__(self):
            self.messages_sent = []
        
        async def broadcast(self, message: dict):
            self.messages_sent.append(message)
        
        async def connect(self, websocket):
            pass
        
        def disconnect(self, websocket):
            pass
    
    return MockWebSocketManager()

# ================================
# 🎯 MARKERS PERSONALIZADOS
# ================================

def pytest_configure(config):
    """Configuração personalizada do pytest"""
    config.addinivalue_line(
        "markers", "emotion: marca testes relacionados ao sistema emocional"
    )
    config.addinivalue_line(
        "markers", "thought: marca testes relacionados ao sistema de pensamentos"
    )
    config.addinivalue_line(
        "markers", "personality: marca testes relacionados ao sistema de personalidade"
    )
    config.addinivalue_line(
        "markers", "memory: marca testes relacionados ao sistema de memória"
    )
    config.addinivalue_line(
        "markers", "integration: marca testes de integração"
    )
    config.addinivalue_line(
        "markers", "slow: marca testes que demoram para executar"
    )
    config.addinivalue_line(
        "markers", "websocket: marca testes de WebSocket"
    )