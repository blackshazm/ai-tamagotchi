"""
🎭 AI-TAMAGO PYDANTIC SCHEMAS
Modelos de dados expandidos para o sistema AI-Tamago
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Dict, Optional, Any, Union
from datetime import datetime
from enum import Enum
import uuid

# ================================
# 🎭 MODELOS DE EMOÇÕES
# ================================

class EmotionType(str, Enum):
    """Tipos de emoções primárias do AI-Tamago"""
    JOY = "joy"
    SADNESS = "sadness"
    ANGER = "anger"
    FEAR = "fear"
    SURPRISE = "surprise"
    DISGUST = "disgust"
    LOVE = "love"
    EXCITEMENT = "excitement"
    CALM = "calm"
    ANXIETY = "anxiety"
    CURIOSITY = "curiosity"
    BOREDOM = "boredom"
    PRIDE = "pride"
    SHAME = "shame"
    GRATITUDE = "gratitude"
    FRUSTRATION = "frustration"

class EmotionIntensity(str, Enum):
    """Níveis de intensidade emocional"""
    VERY_LOW = "very_low"      # 0.0 - 0.2
    LOW = "low"                # 0.2 - 0.4
    MODERATE = "moderate"      # 0.4 - 0.6
    HIGH = "high"              # 0.6 - 0.8
    VERY_HIGH = "very_high"    # 0.8 - 1.0

class EmotionTrigger(str, Enum):
    """Tipos de gatilhos emocionais"""
    USER_INTERACTION = "user_interaction"
    LEARNING_SUCCESS = "learning_success"
    LEARNING_FAILURE = "learning_failure"
    MEMORY_RECALL = "memory_recall"
    SYSTEM_EVENT = "system_event"
    SPONTANEOUS = "spontaneous"
    EXTERNAL_STIMULUS = "external_stimulus"
    INTERNAL_REFLECTION = "internal_reflection"

class EmotionalDimension(BaseModel):
    """Dimensão emocional específica"""
    name: str = Field(..., description="Nome da dimensão emocional")
    value: float = Field(..., ge=0.0, le=1.0, description="Valor da dimensão (0-1)")
    stability: float = Field(..., ge=0.0, le=1.0, description="Estabilidade da dimensão")
    trend: str = Field(..., description="Tendência: 'increasing', 'decreasing', 'stable'")

class EmotionalState(BaseModel):
    """Estado emocional completo do AI-Tamago"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.now)
    
    # Emoção primária
    primary_emotion: EmotionType = Field(..., description="Emoção dominante")
    primary_intensity: float = Field(..., ge=0.0, le=1.0, description="Intensidade da emoção primária")
    
    # Emoções secundárias
    secondary_emotions: Dict[EmotionType, float] = Field(
        default_factory=dict, 
        description="Emoções secundárias e suas intensidades"
    )
    
    # Dimensões emocionais
    valence: float = Field(..., ge=-1.0, le=1.0, description="Valência: negativo (-1) a positivo (+1)")
    arousal: float = Field(..., ge=0.0, le=1.0, description="Ativação: calmo (0) a excitado (1)")
    dominance: float = Field(..., ge=0.0, le=1.0, description="Dominância: submisso (0) a dominante (1)")
    
    # Contexto
    trigger: Optional[EmotionTrigger] = Field(None, description="Gatilho que causou esta emoção")
    context: Dict[str, Any] = Field(default_factory=dict, description="Contexto adicional")
    
    # Metadados
    duration_seconds: Optional[float] = Field(None, description="Duração prevista em segundos")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confiança na detecção emocional")
    
    @field_validator('secondary_emotions')
    def validate_secondary_emotions(cls, v):
        """Valida que intensidades secundárias estão no range correto"""
        for emotion, intensity in v.items():
            if not 0.0 <= intensity <= 1.0:
                raise ValueError(f"Intensidade de {emotion} deve estar entre 0.0 e 1.0")
        return v

class EmotionalStateResponse(EmotionalState):
    """Resposta de estado emocional com dados adicionais"""
    emotional_dimensions: List[EmotionalDimension] = Field(
        default_factory=list,
        description="Dimensões emocionais detalhadas"
    )
    stability_score: float = Field(..., ge=0.0, le=1.0, description="Score de estabilidade emocional")
    predicted_next_emotion: Optional[EmotionType] = Field(None, description="Próxima emoção prevista")
    transition_probability: Optional[float] = Field(None, description="Probabilidade de transição")

class EmotionTriggerRequest(BaseModel):
    """Request para disparar mudança emocional"""
    trigger_event: EmotionTrigger = Field(..., description="Tipo de evento gatilho")
    intensity: float = Field(..., ge=0.0, le=1.0, description="Intensidade do gatilho")
    context: Dict[str, Any] = Field(default_factory=dict, description="Contexto do evento")
    user_input: Optional[str] = Field(None, description="Input do usuário relacionado")
    force_emotion: Optional[EmotionType] = Field(None, description="Forçar emoção específica")

class EmotionHistoryResponse(BaseModel):
    """Resposta de histórico emocional"""
    id: str
    timestamp: datetime
    primary_emotion: EmotionType
    primary_intensity: float
    valence: float
    arousal: float
    dominance: float
    trigger: Optional[EmotionTrigger]
    duration_seconds: Optional[float]
    transition_from: Optional[EmotionType] = Field(None, description="Emoção anterior")

# ================================
# 🧠 MODELOS DE PENSAMENTOS
# ================================

class ThoughtType(str, Enum):
    """Tipos de pensamentos do AI-Tamago"""
    REFLECTION = "reflection"           # Reflexão sobre experiências
    CURIOSITY = "curiosity"            # Pensamentos curiosos
    MEMORY = "memory"                  # Recordações
    PLANNING = "planning"              # Planejamento futuro
    OBSERVATION = "observation"        # Observações do ambiente
    EMOTION_PROCESSING = "emotion_processing"  # Processamento emocional
    LEARNING = "learning"              # Insights de aprendizado
    SOCIAL = "social"                  # Pensamentos sobre interações
    CREATIVE = "creative"              # Pensamentos criativos
    PHILOSOPHICAL = "philosophical"    # Reflexões filosóficas
    SPONTANEOUS = "spontaneous"        # Pensamentos espontâneos

class ThoughtPrivacy(str, Enum):
    """Níveis de privacidade dos pensamentos"""
    PUBLIC = "public"          # Compartilhado com usuário
    PRIVATE = "private"        # Interno, não compartilhado
    SEMI_PRIVATE = "semi_private"  # Compartilhado em certas condições

class Thought(BaseModel):
    """Pensamento individual do AI-Tamago"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.now)
    
    # Conteúdo
    content: str = Field(..., min_length=1, max_length=500, description="Conteúdo do pensamento")
    type: ThoughtType = Field(..., description="Tipo de pensamento")
    privacy_level: ThoughtPrivacy = Field(default=ThoughtPrivacy.PRIVATE, description="Nível de privacidade")
    
    # Contexto emocional
    emotional_context: Optional[EmotionType] = Field(None, description="Emoção associada")
    emotional_intensity: Optional[float] = Field(None, ge=0.0, le=1.0, description="Intensidade emocional")
    
    # Metadados
    relevance_score: float = Field(..., ge=0.0, le=1.0, description="Relevância do pensamento")
    complexity: float = Field(..., ge=0.0, le=1.0, description="Complexidade do pensamento")
    originality: float = Field(..., ge=0.0, le=1.0, description="Originalidade do pensamento")
    
    # Relacionamentos
    triggered_by: Optional[str] = Field(None, description="ID do evento que triggou o pensamento")
    related_memories: List[str] = Field(default_factory=list, description="IDs de memórias relacionadas")
    
    # Estado
    is_shared: bool = Field(default=False, description="Se foi compartilhado com o usuário")
    access_count: int = Field(default=0, description="Quantas vezes foi acessado")

class ThoughtResponse(Thought):
    """Resposta de pensamento com dados adicionais"""
    emotional_impact: Optional[float] = Field(None, description="Impacto emocional do pensamento")
    memory_strength: Optional[float] = Field(None, description="Força da memória associada")
    sharing_probability: Optional[float] = Field(None, description="Probabilidade de compartilhamento")

class ThoughtGenerationRequest(BaseModel):
    """Request para geração de pensamento"""
    thought_type: Optional[ThoughtType] = Field(None, description="Tipo específico de pensamento")
    context: Dict[str, Any] = Field(default_factory=dict, description="Contexto para geração")
    emotional_context: Optional[EmotionType] = Field(None, description="Contexto emocional")
    force_generation: bool = Field(default=False, description="Forçar geração mesmo se não natural")
    privacy_preference: Optional[ThoughtPrivacy] = Field(None, description="Preferência de privacidade")

class ThoughtStreamResponse(BaseModel):
    """Resposta de stream de pensamentos"""
    id: str
    timestamp: datetime
    content: str
    type: ThoughtType
    privacy_level: ThoughtPrivacy
    emotional_context: Optional[EmotionType]
    relevance_score: float
    is_shared: bool

# ================================
# 🌱 MODELOS DE PERSONALIDADE
# ================================

class PersonalityTrait(str, Enum):
    """Traços de personalidade Big Five + específicos AI-Tamago"""
    # Big Five
    OPENNESS = "openness"
    CONSCIENTIOUSNESS = "conscientiousness"
    EXTRAVERSION = "extraversion"
    AGREEABLENESS = "agreeableness"
    NEUROTICISM = "neuroticism"
    
    # Específicos AI-Tamago
    CURIOSITY = "curiosity"
    PLAYFULNESS = "playfulness"
    EMPATHY = "empathy"
    CREATIVITY = "creativity"
    ANALYTICAL_THINKING = "analytical_thinking"
    SOCIAL_ORIENTATION = "social_orientation"
    LEARNING_EAGERNESS = "learning_eagerness"
    EMOTIONAL_STABILITY = "emotional_stability"
    ADAPTABILITY = "adaptability"
    INDEPENDENCE = "independence"

class PersonalityDimension(BaseModel):
    """Dimensão específica da personalidade"""
    trait: PersonalityTrait = Field(..., description="Traço de personalidade")
    value: float = Field(..., ge=0.0, le=1.0, description="Valor do traço (0-1)")
    stability: float = Field(..., ge=0.0, le=1.0, description="Estabilidade do traço")
    development_trend: str = Field(..., description="Tendência de desenvolvimento")
    last_change: datetime = Field(default_factory=datetime.now)
    influence_factors: List[str] = Field(default_factory=list, description="Fatores que influenciam")

class PersonalityState(BaseModel):
    """Estado completo da personalidade"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.now)
    
    # Traços principais
    personality_dimensions: List[PersonalityDimension] = Field(
        ..., 
        description="Dimensões da personalidade"
    )
    
    # Perfil comportamental
    communication_style: str = Field(..., description="Estilo de comunicação predominante")
    learning_style: str = Field(..., description="Estilo de aprendizagem preferido")
    social_behavior: str = Field(..., description="Comportamento social típico")
    
    # Metadados
    maturity_level: float = Field(..., ge=0.0, le=1.0, description="Nível de maturidade")
    consistency_score: float = Field(..., ge=0.0, le=1.0, description="Consistência da personalidade")
    development_stage: str = Field(..., description="Estágio de desenvolvimento")
    
    # Influências
    recent_influences: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Influências recentes na personalidade"
    )

class PersonalityResponse(PersonalityState):
    """Resposta de personalidade com análises adicionais"""
    big_five_summary: Dict[str, float] = Field(
        default_factory=dict,
        description="Resumo dos traços Big Five"
    )
    behavioral_predictions: List[str] = Field(
        default_factory=list,
        description="Predições comportamentais"
    )
    compatibility_scores: Dict[str, float] = Field(
        default_factory=dict,
        description="Scores de compatibilidade com diferentes tipos"
    )

class PersonalityEvolutionResponse(BaseModel):
    """Resposta de evolução da personalidade"""
    period_start: datetime
    period_end: datetime
    trait_changes: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Mudanças nos traços"
    )
    major_influences: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Principais influências"
    )
    development_milestones: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Marcos de desenvolvimento"
    )
    stability_analysis: Dict[str, float] = Field(
        default_factory=dict,
        description="Análise de estabilidade"
    )

class PersonalityInfluenceRequest(BaseModel):
    """Request para aplicar influência na personalidade"""
    influence_type: str = Field(..., description="Tipo de influência")
    influence_data: Dict[str, Any] = Field(..., description="Dados da influência")
    strength: float = Field(..., ge=0.0, le=1.0, description="Força da influência")
    source: str = Field(..., description="Fonte da influência")
    target_traits: Optional[List[PersonalityTrait]] = Field(None, description="Traços específicos a influenciar")

# ================================
# 💾 MODELOS DE MEMÓRIA EMOCIONAL
# ================================

class MemoryType(str, Enum):
    """Tipos de memória emocional"""
    INTERACTION = "interaction"        # Interação com usuário
    LEARNING = "learning"             # Experiência de aprendizado
    EMOTIONAL_EVENT = "emotional_event"  # Evento emocional significativo
    ACHIEVEMENT = "achievement"       # Conquista ou sucesso
    FAILURE = "failure"              # Falha ou erro
    DISCOVERY = "discovery"          # Descoberta ou insight
    RELATIONSHIP = "relationship"    # Memória relacional
    SENSORY = "sensory"             # Memória sensorial

class EmotionalMemory(BaseModel):
    """Memória emocional individual"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.now)
    
    # Conteúdo
    content: str = Field(..., description="Conteúdo da memória")
    memory_type: MemoryType = Field(..., description="Tipo de memória")
    
    # Contexto emocional
    associated_emotion: EmotionType = Field(..., description="Emoção associada")
    emotional_intensity: float = Field(..., ge=0.0, le=1.0, description="Intensidade emocional")
    valence: float = Field(..., ge=-1.0, le=1.0, description="Valência da memória")
    
    # Importância e acesso
    importance_score: float = Field(..., ge=0.0, le=1.0, description="Importância da memória")
    access_count: int = Field(default=0, description="Quantas vezes foi acessada")
    last_accessed: Optional[datetime] = Field(None, description="Último acesso")
    
    # Relacionamentos
    related_memories: List[str] = Field(default_factory=list, description="Memórias relacionadas")
    triggered_by: Optional[str] = Field(None, description="ID do evento que criou a memória")
    
    # Metadados
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confiança na memória")
    vividness: float = Field(..., ge=0.0, le=1.0, description="Vivacidade da memória")
    decay_rate: float = Field(default=0.01, description="Taxa de decaimento da memória")

class EmotionalMemoryResponse(EmotionalMemory):
    """Resposta de memória emocional com dados adicionais"""
    similarity_score: Optional[float] = Field(None, description="Score de similaridade na busca")
    emotional_impact: Optional[float] = Field(None, description="Impacto emocional atual")
    retrieval_context: Optional[Dict[str, Any]] = Field(None, description="Contexto de recuperação")

class MemorySearchRequest(BaseModel):
    """Request para busca de memórias"""
    query: str = Field(..., description="Consulta de busca")
    emotional_context: Optional[EmotionType] = Field(None, description="Contexto emocional")
    memory_types: Optional[List[MemoryType]] = Field(None, description="Tipos de memória a buscar")
    time_range: Optional[Dict[str, datetime]] = Field(None, description="Range temporal")
    similarity_threshold: float = Field(default=0.5, ge=0.0, le=1.0, description="Threshold de similaridade")
    max_results: int = Field(default=10, ge=1, le=50, description="Máximo de resultados")

# ================================
# 🔌 MODELOS DE WEBSOCKET
# ================================

class WebSocketEventType(str, Enum):
    """Tipos de eventos WebSocket"""
    EMOTION_CHANGE = "emotion_change"
    NEW_THOUGHT = "new_thought"
    PERSONALITY_EVOLUTION = "personality_evolution"
    MEMORY_FORMATION = "memory_formation"
    SYSTEM_STATUS = "system_status"
    USER_COMMAND = "user_command"
    ERROR = "error"

class WebSocketMessage(BaseModel):
    """Mensagem WebSocket"""
    type: WebSocketEventType = Field(..., description="Tipo de evento")
    data: Dict[str, Any] = Field(..., description="Dados do evento")
    timestamp: datetime = Field(default_factory=datetime.now)
    session_id: Optional[str] = Field(None, description="ID da sessão")

# ================================
# 📊 MODELOS DE STATUS E MÉTRICAS
# ================================

class ComponentStatus(BaseModel):
    """Status de um componente do sistema"""
    name: str = Field(..., description="Nome do componente")
    status: str = Field(..., description="Status: 'healthy', 'warning', 'error'")
    last_check: datetime = Field(default_factory=datetime.now)
    details: Dict[str, Any] = Field(default_factory=dict, description="Detalhes adicionais")

class AITamagoStatusResponse(BaseModel):
    """Resposta de status do sistema AI-Tamago"""
    system_health: str = Field(..., description="Saúde geral do sistema")
    components: List[ComponentStatus] = Field(default_factory=list, description="Status dos componentes")
    current_emotion: Optional[EmotionType] = Field(None, description="Emoção atual")
    active_thoughts: int = Field(default=0, description="Número de pensamentos ativos")
    memory_count: int = Field(default=0, description="Número de memórias")
    websocket_connections: int = Field(default=0, description="Conexões WebSocket ativas")
    uptime_seconds: float = Field(default=0.0, description="Tempo de atividade em segundos")
    last_update: datetime = Field(default_factory=datetime.now)

class SystemMetricsResponse(BaseModel):
    """Resposta de métricas do sistema"""
    period_hours: float = Field(..., description="Período das métricas em horas")
    
    emotion_metrics: Dict[str, Any] = Field(
        default_factory=dict,
        description="Métricas emocionais"
    )
    
    thought_metrics: Dict[str, Any] = Field(
        default_factory=dict,
        description="Métricas de pensamentos"
    )
    
    memory_metrics: Dict[str, Any] = Field(
        default_factory=dict,
        description="Métricas de memória"
    )
    
    personality_metrics: Dict[str, Any] = Field(
        default_factory=dict,
        description="Métricas de personalidade"
    )
    
    system_performance: Dict[str, Any] = Field(
        default_factory=dict,
        description="Métricas de performance"
    )
    
    generated_at: datetime = Field(default_factory=datetime.now)

# ================================
# 🔧 MODELOS DE CONFIGURAÇÃO
# ================================

class AITamagoConfig(BaseModel):
    """Configuração do sistema AI-Tamago"""
    
    # Configurações emocionais
    emotion_update_interval: int = Field(default=30, description="Intervalo de atualização emocional (segundos)")
    emotion_decay_rate: float = Field(default=0.1, description="Taxa de decaimento emocional")
    emotion_sensitivity: float = Field(default=0.7, description="Sensibilidade emocional")
    
    # Configurações de pensamentos
    thought_generation_interval: int = Field(default=60, description="Intervalo de geração de pensamentos (segundos)")
    max_active_thoughts: int = Field(default=10, description="Máximo de pensamentos ativos")
    thought_sharing_probability: float = Field(default=0.3, description="Probabilidade de compartilhar pensamentos")
    
    # Configurações de personalidade
    personality_evolution_rate: float = Field(default=0.01, description="Taxa de evolução da personalidade")
    personality_stability_threshold: float = Field(default=0.8, description="Threshold de estabilidade")
    
    # Configurações de memória
    memory_retention_days: int = Field(default=365, description="Dias de retenção de memória")
    memory_importance_threshold: float = Field(default=0.5, description="Threshold de importância para retenção")
    max_memories: int = Field(default=10000, description="Máximo de memórias armazenadas")
    
    # Configurações de sistema
    websocket_heartbeat_interval: int = Field(default=30, description="Intervalo de heartbeat WebSocket")
    metrics_calculation_interval: int = Field(default=300, description="Intervalo de cálculo de métricas")
    
    model_config = {
        "use_enum_values": True,
        "validate_assignment": True
    }