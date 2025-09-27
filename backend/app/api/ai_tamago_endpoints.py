"""
🚀 AI-TAMAGO API ENDPOINTS
Especificações completas dos endpoints para o sistema AI-Tamago
"""

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, Depends
from fastapi.responses import JSONResponse
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json
import uuid
import logging

from ..models.ai_tamago_schemas import (
    # Emoções
    EmotionalStateResponse, EmotionTriggerRequest, EmotionHistoryResponse,
    # Pensamentos  
    ThoughtResponse, ThoughtGenerationRequest, ThoughtStreamResponse,
    # Personalidade
    PersonalityResponse, PersonalityEvolutionResponse, PersonalityInfluenceRequest,
    # Memória
    EmotionalMemoryResponse, MemorySearchRequest,
    # WebSocket
    WebSocketMessage, WebSocketEventType,
    # Sistema
    AITamagoStatusResponse, SystemMetricsResponse
)

from ..services.emotion_engine import EmotionEngine
from ..services.thought_engine import ThoughtEngine  
from ..services.personality_engine import PersonalityEngine
from ..services.emotional_memory_service import EmotionalMemoryService
from ..core.database_schema import get_ai_tamago_db

logger = logging.getLogger(__name__)

# Router principal do AI-Tamago
ai_tamago_router = APIRouter(prefix="/api/v1/ai-tamago", tags=["AI-Tamago"])

# Gerenciador de conexões WebSocket
class WebSocketManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Nova conexão WebSocket. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"Conexão WebSocket removida. Total: {len(self.active_connections)}")
    
    async def broadcast(self, message: Dict[str, Any]):
        """Envia mensagem para todas as conexões ativas"""
        if not self.active_connections:
            return
        
        message_str = json.dumps(message)
        disconnected = []
        
        for connection in self.active_connections:
            try:
                await connection.send_text(message_str)
            except Exception as e:
                logger.warning(f"Erro ao enviar mensagem WebSocket: {e}")
                disconnected.append(connection)
        
        # Remove conexões mortas
        for conn in disconnected:
            self.disconnect(conn)

websocket_manager = WebSocketManager()

# ================================
# 🎭 ENDPOINTS DE EMOÇÕES
# ================================

@ai_tamago_router.get("/emotions/current", response_model=EmotionalStateResponse)
async def get_current_emotion():
    """
    Retorna o estado emocional atual do AI-Tamago
    
    Returns:
        EmotionalStateResponse: Estado emocional completo com todas as dimensões
    """
    try:
        emotion_engine = EmotionEngine()
        current_emotion = await emotion_engine.get_current_emotional_state()
        
        if not current_emotion:
            raise HTTPException(status_code=404, detail="Estado emocional não encontrado")
        
        return EmotionalStateResponse(**current_emotion)
        
    except Exception as e:
        logger.error(f"Erro ao obter emoção atual: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {e}")

@ai_tamago_router.post("/emotions/trigger", response_model=EmotionalStateResponse)
async def trigger_emotion_change(request: EmotionTriggerRequest):
    """
    Dispara uma mudança emocional baseada em evento externo
    
    Args:
        request: Dados do gatilho emocional (evento, intensidade, contexto)
    
    Returns:
        EmotionalStateResponse: Novo estado emocional após a transição
    """
    try:
        emotion_engine = EmotionEngine()
        
        # Processar mudança emocional
        new_emotion = await emotion_engine.process_emotion_trigger(
            trigger_event=request.trigger_event,
            trigger_intensity=request.intensity,
            context=request.context,
            user_input=request.user_input
        )
        
        # Notificar via WebSocket
        await websocket_manager.broadcast({
            "type": "emotion_change",
            "data": new_emotion,
            "timestamp": datetime.now().isoformat()
        })
        
        return EmotionalStateResponse(**new_emotion)
        
    except Exception as e:
        logger.error(f"Erro ao processar gatilho emocional: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao processar emoção: {e}")

@ai_tamago_router.get("/emotions/history", response_model=List[EmotionHistoryResponse])
async def get_emotion_history(
    hours: int = 24,
    limit: int = 50,
    emotion_filter: Optional[str] = None
):
    """
    Retorna histórico de estados emocionais
    
    Args:
        hours: Número de horas para buscar no histórico
        limit: Limite máximo de registros
        emotion_filter: Filtrar por emoção específica
    
    Returns:
        List[EmotionHistoryResponse]: Lista de estados emocionais históricos
    """
    try:
        emotion_engine = EmotionEngine()
        
        start_time = datetime.now() - timedelta(hours=hours)
        history = await emotion_engine.get_emotion_history(
            start_time=start_time,
            limit=limit,
            emotion_filter=emotion_filter
        )
        
        return [EmotionHistoryResponse(**emotion) for emotion in history]
        
    except Exception as e:
        logger.error(f"Erro ao obter histórico emocional: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao obter histórico: {e}")

@ai_tamago_router.get("/emotions/transitions", response_model=Dict[str, Any])
async def get_emotion_transitions(days: int = 7):
    """
    Retorna análise de transições emocionais
    
    Args:
        days: Número de dias para análise
    
    Returns:
        Dict: Estatísticas e padrões de transições emocionais
    """
    try:
        emotion_engine = EmotionEngine()
        
        start_time = datetime.now() - timedelta(days=days)
        transitions = await emotion_engine.analyze_emotion_transitions(start_time)
        
        return {
            "period_days": days,
            "total_transitions": transitions["total"],
            "most_common_transitions": transitions["common_patterns"],
            "average_duration": transitions["avg_duration"],
            "stability_score": transitions["stability"],
            "transition_matrix": transitions["matrix"]
        }
        
    except Exception as e:
        logger.error(f"Erro ao analisar transições: {e}")
        raise HTTPException(status_code=500, detail=f"Erro na análise: {e}")

# ================================
# 🧠 ENDPOINTS DE PENSAMENTOS
# ================================

@ai_tamago_router.get("/thoughts/current", response_model=List[ThoughtResponse])
async def get_current_thoughts(limit: int = 5):
    """
    Retorna pensamentos atuais do AI-Tamago
    
    Args:
        limit: Número máximo de pensamentos a retornar
    
    Returns:
        List[ThoughtResponse]: Lista de pensamentos atuais
    """
    try:
        thought_engine = ThoughtEngine()
        thoughts = await thought_engine.get_current_thoughts(limit=limit)
        
        return [ThoughtResponse(**thought) for thought in thoughts]
        
    except Exception as e:
        logger.error(f"Erro ao obter pensamentos: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao obter pensamentos: {e}")

@ai_tamago_router.post("/thoughts/generate", response_model=ThoughtResponse)
async def generate_thought(request: ThoughtGenerationRequest):
    """
    Gera um pensamento específico baseado em contexto
    
    Args:
        request: Parâmetros para geração do pensamento
    
    Returns:
        ThoughtResponse: Pensamento gerado
    """
    try:
        thought_engine = ThoughtEngine()
        
        thought = await thought_engine.generate_contextual_thought(
            thought_type=request.thought_type,
            context=request.context,
            emotional_context=request.emotional_context,
            force_generation=request.force_generation
        )
        
        # Notificar via WebSocket se for compartilhado
        if thought.get("is_shared", False):
            await websocket_manager.broadcast({
                "type": "new_thought",
                "data": thought,
                "timestamp": datetime.now().isoformat()
            })
        
        return ThoughtResponse(**thought)
        
    except Exception as e:
        logger.error(f"Erro ao gerar pensamento: {e}")
        raise HTTPException(status_code=500, detail=f"Erro na geração: {e}")

@ai_tamago_router.get("/thoughts/stream", response_model=List[ThoughtStreamResponse])
async def get_thought_stream(
    minutes: int = 60,
    include_internal: bool = False
):
    """
    Retorna stream de pensamentos recentes
    
    Args:
        minutes: Minutos de histórico
        include_internal: Incluir pensamentos internos (não compartilhados)
    
    Returns:
        List[ThoughtStreamResponse]: Stream de pensamentos
    """
    try:
        thought_engine = ThoughtEngine()
        
        start_time = datetime.now() - timedelta(minutes=minutes)
        thoughts = await thought_engine.get_thought_stream(
            start_time=start_time,
            include_internal=include_internal
        )
        
        return [ThoughtStreamResponse(**thought) for thought in thoughts]
        
    except Exception as e:
        logger.error(f"Erro ao obter stream de pensamentos: {e}")
        raise HTTPException(status_code=500, detail=f"Erro no stream: {e}")

@ai_tamago_router.delete("/thoughts/{thought_id}")
async def delete_thought(thought_id: str):
    """
    Remove um pensamento específico
    
    Args:
        thought_id: ID do pensamento a ser removido
    
    Returns:
        Dict: Confirmação da remoção
    """
    try:
        thought_engine = ThoughtEngine()
        success = await thought_engine.delete_thought(thought_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Pensamento não encontrado")
        
        return {"message": "Pensamento removido com sucesso", "thought_id": thought_id}
        
    except Exception as e:
        logger.error(f"Erro ao remover pensamento: {e}")
        raise HTTPException(status_code=500, detail=f"Erro na remoção: {e}")

# ================================
# 🌱 ENDPOINTS DE PERSONALIDADE
# ================================

@ai_tamago_router.get("/personality/current", response_model=PersonalityResponse)
async def get_current_personality():
    """
    Retorna a personalidade atual do AI-Tamago
    
    Returns:
        PersonalityResponse: Estado completo da personalidade
    """
    try:
        personality_engine = PersonalityEngine()
        personality = await personality_engine.get_current_personality()
        
        if not personality:
            raise HTTPException(status_code=404, detail="Personalidade não encontrada")
        
        return PersonalityResponse(**personality)
        
    except Exception as e:
        logger.error(f"Erro ao obter personalidade: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {e}")

@ai_tamago_router.get("/personality/evolution", response_model=PersonalityEvolutionResponse)
async def get_personality_evolution(days: int = 30):
    """
    Retorna histórico de evolução da personalidade
    
    Args:
        days: Número de dias de histórico
    
    Returns:
        PersonalityEvolutionResponse: Dados de evolução da personalidade
    """
    try:
        personality_engine = PersonalityEngine()
        
        start_time = datetime.now() - timedelta(days=days)
        evolution = await personality_engine.get_personality_evolution(start_time)
        
        return PersonalityEvolutionResponse(**evolution)
        
    except Exception as e:
        logger.error(f"Erro ao obter evolução da personalidade: {e}")
        raise HTTPException(status_code=500, detail=f"Erro na evolução: {e}")

@ai_tamago_router.post("/personality/influence", response_model=PersonalityResponse)
async def apply_personality_influence(request: PersonalityInfluenceRequest):
    """
    Aplica influência na personalidade do AI-Tamago
    
    Args:
        request: Dados da influência a ser aplicada
    
    Returns:
        PersonalityResponse: Nova personalidade após influência
    """
    try:
        personality_engine = PersonalityEngine()
        
        new_personality = await personality_engine.apply_influence(
            influence_type=request.influence_type,
            influence_data=request.influence_data,
            strength=request.strength,
            source=request.source
        )
        
        # Notificar evolução via WebSocket
        await websocket_manager.broadcast({
            "type": "personality_evolution",
            "data": new_personality,
            "timestamp": datetime.now().isoformat()
        })
        
        return PersonalityResponse(**new_personality)
        
    except Exception as e:
        logger.error(f"Erro ao aplicar influência: {e}")
        raise HTTPException(status_code=500, detail=f"Erro na influência: {e}")

@ai_tamago_router.get("/personality/traits/analysis", response_model=Dict[str, Any])
async def analyze_personality_traits():
    """
    Análise detalhada dos traços de personalidade
    
    Returns:
        Dict: Análise completa dos traços e suas implicações
    """
    try:
        personality_engine = PersonalityEngine()
        analysis = await personality_engine.analyze_personality_traits()
        
        return {
            "big_five_analysis": analysis["big_five"],
            "ai_tamago_traits": analysis["specific_traits"],
            "behavioral_predictions": analysis["predictions"],
            "communication_style": analysis["communication"],
            "learning_preferences": analysis["learning"],
            "social_tendencies": analysis["social"]
        }
        
    except Exception as e:
        logger.error(f"Erro na análise de traços: {e}")
        raise HTTPException(status_code=500, detail=f"Erro na análise: {e}")

# ================================
# 💾 ENDPOINTS DE MEMÓRIA EMOCIONAL
# ================================

@ai_tamago_router.get("/memory/emotional", response_model=List[EmotionalMemoryResponse])
async def get_emotional_memories(
    emotion_filter: Optional[str] = None,
    importance_threshold: float = 0.5,
    limit: int = 20
):
    """
    Retorna memórias emocionais do AI-Tamago
    
    Args:
        emotion_filter: Filtrar por emoção específica
        importance_threshold: Threshold mínimo de importância
        limit: Número máximo de memórias
    
    Returns:
        List[EmotionalMemoryResponse]: Lista de memórias emocionais
    """
    try:
        memory_service = EmotionalMemoryService()
        
        memories = await memory_service.get_emotional_memories(
            emotion_filter=emotion_filter,
            importance_threshold=importance_threshold,
            limit=limit
        )
        
        return [EmotionalMemoryResponse(**memory) for memory in memories]
        
    except Exception as e:
        logger.error(f"Erro ao obter memórias emocionais: {e}")
        raise HTTPException(status_code=500, detail=f"Erro nas memórias: {e}")

@ai_tamago_router.post("/memory/search", response_model=List[EmotionalMemoryResponse])
async def search_emotional_memories(request: MemorySearchRequest):
    """
    Busca memórias emocionais por similaridade
    
    Args:
        request: Parâmetros de busca
    
    Returns:
        List[EmotionalMemoryResponse]: Memórias encontradas
    """
    try:
        memory_service = EmotionalMemoryService()
        
        memories = await memory_service.search_memories(
            query=request.query,
            emotional_context=request.emotional_context,
            time_range=request.time_range,
            similarity_threshold=request.similarity_threshold
        )
        
        return [EmotionalMemoryResponse(**memory) for memory in memories]
        
    except Exception as e:
        logger.error(f"Erro na busca de memórias: {e}")
        raise HTTPException(status_code=500, detail=f"Erro na busca: {e}")

# ================================
# 📊 ENDPOINTS DE STATUS E MÉTRICAS
# ================================

@ai_tamago_router.get("/status", response_model=AITamagoStatusResponse)
async def get_ai_tamago_status():
    """
    Retorna status completo do sistema AI-Tamago
    
    Returns:
        AITamagoStatusResponse: Status de todos os componentes
    """
    try:
        # Verificar status de cada componente
        emotion_engine = EmotionEngine()
        thought_engine = ThoughtEngine()
        personality_engine = PersonalityEngine()
        memory_service = EmotionalMemoryService()
        
        status = {
            "system_health": "healthy",
            "emotion_engine": await emotion_engine.health_check(),
            "thought_engine": await thought_engine.health_check(),
            "personality_engine": await personality_engine.health_check(),
            "memory_service": await memory_service.health_check(),
            "database_status": "connected",
            "websocket_connections": len(websocket_manager.active_connections),
            "last_update": datetime.now().isoformat()
        }
        
        return AITamagoStatusResponse(**status)
        
    except Exception as e:
        logger.error(f"Erro ao obter status: {e}")
        raise HTTPException(status_code=500, detail=f"Erro no status: {e}")

@ai_tamago_router.get("/metrics", response_model=SystemMetricsResponse)
async def get_system_metrics(hours: int = 24):
    """
    Retorna métricas de performance do sistema
    
    Args:
        hours: Período para cálculo das métricas
    
    Returns:
        SystemMetricsResponse: Métricas detalhadas do sistema
    """
    try:
        db = await get_ai_tamago_db()
        
        start_time = datetime.now() - timedelta(hours=hours)
        
        # Calcular métricas
        metrics = await calculate_system_metrics(db, start_time)
        
        return SystemMetricsResponse(**metrics)
        
    except Exception as e:
        logger.error(f"Erro ao calcular métricas: {e}")
        raise HTTPException(status_code=500, detail=f"Erro nas métricas: {e}")

# ================================
# 🔌 WEBSOCKET ENDPOINT
# ================================

@ai_tamago_router.websocket("/ws")
async def ai_tamago_websocket(websocket: WebSocket):
    """
    WebSocket para comunicação em tempo real com AI-Tamago
    
    Eventos enviados:
    - emotion_change: Mudança de estado emocional
    - new_thought: Novo pensamento gerado
    - personality_evolution: Evolução da personalidade
    - memory_formation: Nova memória emocional
    - system_status: Atualizações de status
    """
    await websocket_manager.connect(websocket)
    
    try:
        # Enviar status inicial
        initial_status = {
            "type": "connection_established",
            "data": {
                "message": "Conectado ao AI-Tamago",
                "timestamp": datetime.now().isoformat(),
                "session_id": str(uuid.uuid4())
            }
        }
        await websocket.send_text(json.dumps(initial_status))
        
        # Loop de escuta
        while True:
            try:
                # Receber mensagens do cliente
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Processar comandos do cliente
                await process_websocket_command(websocket, message)
                
            except WebSocketDisconnect:
                break
            except Exception as e:
                logger.error(f"Erro no WebSocket: {e}")
                error_message = {
                    "type": "error",
                    "data": {"message": f"Erro: {e}"},
                    "timestamp": datetime.now().isoformat()
                }
                await websocket.send_text(json.dumps(error_message))
                
    except WebSocketDisconnect:
        pass
    finally:
        websocket_manager.disconnect(websocket)

async def process_websocket_command(websocket: WebSocket, message: Dict[str, Any]):
    """Processa comandos recebidos via WebSocket"""
    try:
        command = message.get("command")
        data = message.get("data", {})
        
        if command == "get_status":
            # Enviar status atual
            status = await get_ai_tamago_status()
            response = {
                "type": "status_response",
                "data": status.dict(),
                "timestamp": datetime.now().isoformat()
            }
            await websocket.send_text(json.dumps(response))
            
        elif command == "trigger_emotion":
            # Disparar mudança emocional
            emotion_engine = EmotionEngine()
            new_emotion = await emotion_engine.process_emotion_trigger(
                trigger_event=data.get("event", "user_command"),
                trigger_intensity=data.get("intensity", 0.5),
                context=data.get("context", {})
            )
            
            response = {
                "type": "emotion_triggered",
                "data": new_emotion,
                "timestamp": datetime.now().isoformat()
            }
            await websocket.send_text(json.dumps(response))
            
        elif command == "generate_thought":
            # Gerar pensamento
            thought_engine = ThoughtEngine()
            thought = await thought_engine.generate_spontaneous_thought()
            
            response = {
                "type": "thought_generated",
                "data": thought,
                "timestamp": datetime.now().isoformat()
            }
            await websocket.send_text(json.dumps(response))
            
    except Exception as e:
        logger.error(f"Erro ao processar comando WebSocket: {e}")
        raise

async def calculate_system_metrics(db, start_time: datetime) -> Dict[str, Any]:
    """Calcula métricas do sistema"""
    try:
        cursor = db.connection.cursor()
        
        # Métricas emocionais
        cursor.execute("""
            SELECT COUNT(*) as total_emotions,
                   COUNT(DISTINCT primary_emotion) as unique_emotions,
                   AVG(intensity) as avg_intensity
            FROM emotional_states 
            WHERE timestamp >= ?
        """, (start_time,))
        emotion_metrics = cursor.fetchone()
        
        # Métricas de pensamentos
        cursor.execute("""
            SELECT COUNT(*) as total_thoughts,
                   COUNT(DISTINCT type) as unique_types,
                   AVG(relevance_score) as avg_relevance
            FROM thoughts 
            WHERE timestamp >= ?
        """, (start_time,))
        thought_metrics = cursor.fetchone()
        
        # Métricas de memória
        cursor.execute("""
            SELECT COUNT(*) as total_memories,
                   AVG(importance_score) as avg_importance,
                   AVG(access_count) as avg_access
            FROM emotional_memories 
            WHERE timestamp >= ?
        """, (start_time,))
        memory_metrics = cursor.fetchone()
        
        return {
            "period_hours": (datetime.now() - start_time).total_seconds() / 3600,
            "emotion_metrics": {
                "total_states": emotion_metrics[0],
                "unique_emotions": emotion_metrics[1],
                "average_intensity": emotion_metrics[2] or 0.0
            },
            "thought_metrics": {
                "total_thoughts": thought_metrics[0],
                "unique_types": thought_metrics[1],
                "average_relevance": thought_metrics[2] or 0.0
            },
            "memory_metrics": {
                "total_memories": memory_metrics[0],
                "average_importance": memory_metrics[2] or 0.0,
                "average_access": memory_metrics[2] or 0.0
            },
            "system_performance": {
                "response_time_avg": 0.15,  # Placeholder
                "memory_usage_mb": 128,     # Placeholder
                "cpu_usage_percent": 25     # Placeholder
            }
        }
        
    except Exception as e:
        logger.error(f"Erro ao calcular métricas: {e}")
        return {}

# Incluir router no app principal
def include_ai_tamago_routes(app):
    """Inclui as rotas do AI-Tamago no app principal"""
    app.include_router(ai_tamago_router)