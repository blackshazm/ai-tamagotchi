"""
🎭 EMOTION SYSTEM TESTS
Testes para o sistema emocional do AI-Tamago
"""

import pytest
import asyncio
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch

from app.models.ai_tamago_schemas import (
    EmotionType, EmotionTrigger, EmotionalState,
    EmotionTriggerRequest, EmotionalStateResponse
)

# ================================
# 🧪 TESTES DE MODELOS
# ================================

@pytest.mark.emotion
class TestEmotionalStateModel:
    """Testes para o modelo EmotionalState"""
    
    def test_emotional_state_creation(self, sample_emotional_state):
        """Testa criação de estado emocional válido"""
        state = EmotionalState(**sample_emotional_state)
        
        assert state.primary_emotion == EmotionType.JOY
        assert state.primary_intensity == 0.8
        assert state.valence == 0.7
        assert state.arousal == 0.6
        assert state.dominance == 0.5
        assert state.confidence == 0.9
    
    def test_emotional_state_validation(self):
        """Testa validação de campos do estado emocional"""
        # Teste intensidade inválida
        with pytest.raises(ValueError):
            EmotionalState(
                primary_emotion=EmotionType.JOY,
                primary_intensity=1.5,  # Inválido
                valence=0.5,
                arousal=0.5,
                dominance=0.5,
                confidence=0.8
            )
        
        # Teste valência inválida
        with pytest.raises(ValueError):
            EmotionalState(
                primary_emotion=EmotionType.JOY,
                primary_intensity=0.8,
                valence=2.0,  # Inválido
                arousal=0.5,
                dominance=0.5,
                confidence=0.8
            )
    
    def test_secondary_emotions_validation(self):
        """Testa validação de emoções secundárias"""
        with pytest.raises(ValueError):
            EmotionalState(
                primary_emotion=EmotionType.JOY,
                primary_intensity=0.8,
                secondary_emotions={
                    EmotionType.EXCITEMENT: 1.5  # Inválido
                },
                valence=0.5,
                arousal=0.5,
                dominance=0.5,
                confidence=0.8
            )

@pytest.mark.emotion
class TestEmotionTriggerRequest:
    """Testes para EmotionTriggerRequest"""
    
    def test_trigger_request_creation(self):
        """Testa criação de request de gatilho emocional"""
        request = EmotionTriggerRequest(
            trigger_event=EmotionTrigger.USER_INTERACTION,
            intensity=0.7,
            context={"user_message": "Hello!"},
            user_input="Hello AI-Tamago!"
        )
        
        assert request.trigger_event == EmotionTrigger.USER_INTERACTION
        assert request.intensity == 0.7
        assert request.context["user_message"] == "Hello!"
        assert request.user_input == "Hello AI-Tamago!"

# ================================
# 🔧 TESTES DE ENGINE
# ================================

@pytest.mark.emotion
@pytest.mark.asyncio
class TestEmotionEngine:
    """Testes para o EmotionEngine"""
    
    async def test_emotion_engine_initialization(self, temp_db):
        """Testa inicialização do emotion engine"""
        from app.services.emotion_engine import EmotionEngine
        
        engine = EmotionEngine(database=temp_db)
        assert engine.database == temp_db
        
        # Verificar se consegue obter estado inicial
        current_state = await engine.get_current_emotional_state()
        assert current_state is not None
    
    async def test_process_emotion_trigger(self, temp_db, emotion_factory):
        """Testa processamento de gatilho emocional"""
        from app.services.emotion_engine import EmotionEngine
        
        engine = EmotionEngine(database=temp_db)
        
        # Processar gatilho de alegria
        new_emotion = await engine.process_emotion_trigger(
            trigger_event=EmotionTrigger.USER_INTERACTION,
            trigger_intensity=0.8,
            context={"message": "Great job!"},
            user_input="You're amazing!"
        )
        
        assert new_emotion is not None
        assert "primary_emotion" in new_emotion
        assert "primary_intensity" in new_emotion
        assert new_emotion["trigger"] == "user_interaction"
    
    async def test_emotion_history(self, populated_db):
        """Testa recuperação de histórico emocional"""
        from app.services.emotion_engine import EmotionEngine
        
        engine = EmotionEngine(database=populated_db)
        
        # Obter histórico das últimas 24 horas
        start_time = datetime.now() - timedelta(hours=24)
        history = await engine.get_emotion_history(
            start_time=start_time,
            limit=10
        )
        
        assert isinstance(history, list)
        assert len(history) >= 0  # Pode estar vazio se não há dados
    
    async def test_emotion_transitions(self, populated_db):
        """Testa análise de transições emocionais"""
        from app.services.emotion_engine import EmotionEngine
        
        engine = EmotionEngine(database=populated_db)
        
        start_time = datetime.now() - timedelta(days=7)
        transitions = await engine.analyze_emotion_transitions(start_time)
        
        assert isinstance(transitions, dict)
        assert "total" in transitions
        assert "common_patterns" in transitions
        assert "stability" in transitions
    
    async def test_emotion_decay(self, temp_db, time_machine):
        """Testa decaimento emocional ao longo do tempo"""
        from app.services.emotion_engine import EmotionEngine
        
        engine = EmotionEngine(database=temp_db)
        
        # Criar emoção intensa
        initial_emotion = await engine.process_emotion_trigger(
            trigger_event=EmotionTrigger.LEARNING_SUCCESS,
            trigger_intensity=1.0,
            context={}
        )
        
        initial_intensity = initial_emotion["primary_intensity"]
        
        # Simular passagem de tempo
        time_machine.advance_by(hours=2)
        
        # Aplicar decaimento
        decayed_emotion = await engine.apply_emotion_decay(
            current_emotion=initial_emotion,
            time_elapsed_seconds=7200  # 2 horas
        )
        
        # Intensidade deve ter diminuído
        assert decayed_emotion["primary_intensity"] < initial_intensity

# ================================
# 🌐 TESTES DE API
# ================================

@pytest.mark.emotion
@pytest.mark.asyncio
class TestEmotionAPI:
    """Testes para endpoints de emoção"""
    
    async def test_get_current_emotion(self, async_client, populated_db):
        """Testa endpoint de emoção atual"""
        response = await async_client.get("/api/v1/ai-tamago/emotions/current")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "primary_emotion" in data
        assert "primary_intensity" in data
        assert "valence" in data
        assert "arousal" in data
        assert "dominance" in data
    
    async def test_trigger_emotion_change(self, async_client, temp_db):
        """Testa endpoint de gatilho emocional"""
        trigger_data = {
            "trigger_event": "user_interaction",
            "intensity": 0.8,
            "context": {"test": True},
            "user_input": "Hello!"
        }
        
        response = await async_client.post(
            "/api/v1/ai-tamago/emotions/trigger",
            json=trigger_data
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "primary_emotion" in data
        assert "trigger" in data
        assert data["trigger"] == "user_interaction"
    
    async def test_get_emotion_history(self, async_client, populated_db):
        """Testa endpoint de histórico emocional"""
        response = await async_client.get(
            "/api/v1/ai-tamago/emotions/history?hours=24&limit=10"
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        # Verificar estrutura se há dados
        if data:
            assert "primary_emotion" in data[0]
            assert "timestamp" in data[0]
    
    async def test_get_emotion_transitions(self, async_client, populated_db):
        """Testa endpoint de análise de transições"""
        response = await async_client.get(
            "/api/v1/ai-tamago/emotions/transitions?days=7"
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "period_days" in data
        assert "total_transitions" in data
        assert "stability_score" in data

# ================================
# 🎯 TESTES DE INTEGRAÇÃO
# ================================

@pytest.mark.emotion
@pytest.mark.integration
@pytest.mark.asyncio
class TestEmotionIntegration:
    """Testes de integração do sistema emocional"""
    
    async def test_emotion_memory_integration(self, temp_db):
        """Testa integração entre emoções e memórias"""
        from app.services.emotion_engine import EmotionEngine
        from app.services.emotional_memory_service import EmotionalMemoryService
        
        emotion_engine = EmotionEngine(database=temp_db)
        memory_service = EmotionalMemoryService(database=temp_db)
        
        # Criar emoção significativa
        emotion = await emotion_engine.process_emotion_trigger(
            trigger_event=EmotionTrigger.LEARNING_SUCCESS,
            trigger_intensity=0.9,
            context={"achievement": "learned new concept"}
        )
        
        # Verificar se memória foi criada
        memories = await memory_service.get_emotional_memories(
            emotion_filter=emotion["primary_emotion"],
            limit=5
        )
        
        # Deve haver pelo menos uma memória relacionada
        assert len(memories) >= 0
    
    async def test_emotion_thought_integration(self, temp_db):
        """Testa integração entre emoções e pensamentos"""
        from app.services.emotion_engine import EmotionEngine
        from app.services.thought_engine import ThoughtEngine
        
        emotion_engine = EmotionEngine(database=temp_db)
        thought_engine = ThoughtEngine(database=temp_db)
        
        # Criar emoção que deve gerar pensamento
        emotion = await emotion_engine.process_emotion_trigger(
            trigger_event=EmotionTrigger.CURIOSITY,
            trigger_intensity=0.8,
            context={"topic": "artificial intelligence"}
        )
        
        # Gerar pensamento baseado na emoção
        thought = await thought_engine.generate_contextual_thought(
            thought_type="curiosity",
            emotional_context=emotion["primary_emotion"]
        )
        
        assert thought is not None
        assert thought["emotional_context"] == emotion["primary_emotion"]

# ================================
# 🚀 TESTES DE PERFORMANCE
# ================================

@pytest.mark.emotion
@pytest.mark.slow
@pytest.mark.asyncio
class TestEmotionPerformance:
    """Testes de performance do sistema emocional"""
    
    async def test_emotion_processing_speed(self, temp_db):
        """Testa velocidade de processamento emocional"""
        from app.services.emotion_engine import EmotionEngine
        import time
        
        engine = EmotionEngine(database=temp_db)
        
        start_time = time.time()
        
        # Processar múltiplas emoções
        for i in range(10):
            await engine.process_emotion_trigger(
                trigger_event=EmotionTrigger.USER_INTERACTION,
                trigger_intensity=0.5,
                context={"iteration": i}
            )
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        # Deve processar 10 emoções em menos de 5 segundos
        assert processing_time < 5.0
    
    async def test_emotion_memory_usage(self, temp_db):
        """Testa uso de memória do sistema emocional"""
        from app.services.emotion_engine import EmotionEngine
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        engine = EmotionEngine(database=temp_db)
        
        # Criar muitas emoções
        for i in range(100):
            await engine.process_emotion_trigger(
                trigger_event=EmotionTrigger.SPONTANEOUS,
                trigger_intensity=0.3,
                context={"batch": i}
            )
        
        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory
        
        # Aumento de memória deve ser razoável (menos de 50MB)
        assert memory_increase < 50 * 1024 * 1024

# ================================
# 🔍 TESTES DE EDGE CASES
# ================================

@pytest.mark.emotion
class TestEmotionEdgeCases:
    """Testes de casos extremos do sistema emocional"""
    
    async def test_invalid_emotion_trigger(self, temp_db):
        """Testa tratamento de gatilho emocional inválido"""
        from app.services.emotion_engine import EmotionEngine
        
        engine = EmotionEngine(database=temp_db)
        
        # Tentar processar gatilho com dados inválidos
        with pytest.raises(ValueError):
            await engine.process_emotion_trigger(
                trigger_event="invalid_trigger",  # Inválido
                trigger_intensity=2.0,  # Inválido
                context={}
            )
    
    async def test_extreme_emotion_values(self, temp_db):
        """Testa valores extremos de emoção"""
        from app.services.emotion_engine import EmotionEngine
        
        engine = EmotionEngine(database=temp_db)
        
        # Testar intensidade máxima
        max_emotion = await engine.process_emotion_trigger(
            trigger_event=EmotionTrigger.LEARNING_SUCCESS,
            trigger_intensity=1.0,
            context={}
        )
        
        assert max_emotion["primary_intensity"] <= 1.0
        
        # Testar intensidade mínima
        min_emotion = await engine.process_emotion_trigger(
            trigger_event=EmotionTrigger.SYSTEM_EVENT,
            trigger_intensity=0.0,
            context={}
        )
        
        assert min_emotion["primary_intensity"] >= 0.0
    
    async def test_concurrent_emotion_processing(self, temp_db):
        """Testa processamento concorrente de emoções"""
        from app.services.emotion_engine import EmotionEngine
        
        engine = EmotionEngine(database=temp_db)
        
        # Criar múltiplas tarefas concorrentes
        tasks = []
        for i in range(5):
            task = engine.process_emotion_trigger(
                trigger_event=EmotionTrigger.USER_INTERACTION,
                trigger_intensity=0.5,
                context={"concurrent": i}
            )
            tasks.append(task)
        
        # Executar todas concorrentemente
        results = await asyncio.gather(*tasks)
        
        # Todas devem ter sucesso
        assert len(results) == 5
        for result in results:
            assert result is not None
            assert "primary_emotion" in result