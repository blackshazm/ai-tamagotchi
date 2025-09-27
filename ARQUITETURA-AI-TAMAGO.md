# 🏗️ **ARQUITETURA TÉCNICA AI-TAMAGO**

## 📋 **VISÃO GERAL DA ARQUITETURA**

### **Arquitetura Atual (Base)**
```
┌─────────────────────────────────────────────────────────────┐
│                    TAMAGOTCHI-IA ATUAL                     │
├─────────────────────────────────────────────────────────────┤
│  Frontend Web (HTML/CSS/JS)                                │
├─────────────────────────────────────────────────────────────┤
│  FastAPI Backend                                           │
│  ├── API Endpoints (chat, upload, status)                  │
│  ├── Services (Ollama, Memory)                             │
│  ├── Models (TamagotchiState, ChatMessage)                 │
│  └── Core (Config, Database)                               │
├─────────────────────────────────────────────────────────────┤
│  Ollama LLM (llama3.1:8b)                                  │
├─────────────────────────────────────────────────────────────┤
│  ChromaDB (Memória Vetorial)                               │
└─────────────────────────────────────────────────────────────┘
```

### **Arquitetura AI-Tamago (Alvo)**
```
┌─────────────────────────────────────────────────────────────┐
│                     AI-TAMAGO AVANÇADO                     │
├─────────────────────────────────────────────────────────────┤
│  Frontend Reativo (Vue.js + WebSocket)                     │
│  ├── EmotionIndicator                                      │
│  ├── ThoughtBubble                                         │
│  ├── PersonalityDashboard                                  │
│  └── EmotionalTimeline                                     │
├─────────────────────────────────────────────────────────────┤
│  FastAPI Backend Expandido                                 │
│  ├── API Endpoints                                         │
│  │   ├── /emotions (GET, POST)                             │
│  │   ├── /thoughts (GET, POST)                             │
│  │   ├── /personality (GET, POST)                          │
│  │   └── /websocket (real-time)                            │
│  ├── Services                                              │
│  │   ├── EmotionEngine                                     │
│  │   ├── ThoughtEngine                                     │
│  │   ├── PersonalityEngine                                 │
│  │   ├── LearningService                                   │
│  │   └── EmotionalMemoryService                            │
│  ├── Models                                                │
│  │   ├── EmotionalState                                    │
│  │   ├── Thought                                           │
│  │   ├── Personality                                       │
│  │   └── EmotionalMemory                                   │
│  └── Core                                                  │
│      ├── EmotionConfig                                     │
│      ├── PersonalityConfig                                 │
│      └── ThoughtConfig                                     │
├─────────────────────────────────────────────────────────────┤
│  Ollama LLM + Sentiment Analysis                           │
├─────────────────────────────────────────────────────────────┤
│  ChromaDB + SQLite (Estados Emocionais)                    │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎭 **SISTEMA DE EMOÇÕES**

### **Modelo de Estados Emocionais**
```python
class EmotionalState(BaseModel):
    """Estado emocional complexo do AI-Tamago"""
    
    # Estado primário
    primary_emotion: str = Field(..., description="Emoção principal")
    intensity: float = Field(0.5, ge=0.0, le=1.0, description="Intensidade da emoção")
    
    # Dimensões emocionais (Modelo Circumplex)
    valence: float = Field(0.0, ge=-1.0, le=1.0, description="Valência (negativo/positivo)")
    arousal: float = Field(0.0, ge=-1.0, le=1.0, description="Ativação (calmo/excitado)")
    
    # Atributos comportamentais
    energia: float = Field(0.5, ge=0.0, le=1.0, description="Nível de energia")
    sociabilidade: float = Field(0.5, ge=0.0, le=1.0, description="Tendência social")
    curiosidade: float = Field(0.5, ge=0.0, le=1.0, description="Nível de curiosidade")
    
    # Metadados
    timestamp: datetime = Field(default_factory=datetime.now)
    duration: int = Field(default=0, description="Duração em segundos")
    triggers: List[str] = Field(default=[], description="Gatilhos que causaram a emoção")
    
    # Transições
    previous_emotion: Optional[str] = Field(None, description="Emoção anterior")
    transition_reason: Optional[str] = Field(None, description="Razão da transição")
```

### **Estados Emocionais Disponíveis**
```python
EMOTIONAL_STATES = {
    "feliz": {
        "valence": 0.8, "arousal": 0.6,
        "energia": 0.8, "sociabilidade": 0.9, "curiosidade": 0.7,
        "description": "Estado de alegria e contentamento",
        "visual_indicator": "😊", "color": "#FFD700"
    },
    "triste": {
        "valence": -0.7, "arousal": -0.4,
        "energia": 0.3, "sociabilidade": 0.2, "curiosidade": 0.4,
        "description": "Estado de melancolia e baixa energia",
        "visual_indicator": "😢", "color": "#4682B4"
    },
    "animado": {
        "valence": 0.9, "arousal": 0.9,
        "energia": 0.9, "sociabilidade": 0.8, "curiosidade": 0.9,
        "description": "Estado de alta energia e entusiasmo",
        "visual_indicator": "🤩", "color": "#FF6347"
    },
    "cansado": {
        "valence": -0.2, "arousal": -0.8,
        "energia": 0.2, "sociabilidade": 0.3, "curiosidade": 0.3,
        "description": "Estado de baixa energia e fadiga",
        "visual_indicator": "😴", "color": "#708090"
    },
    "curioso": {
        "valence": 0.5, "arousal": 0.7,
        "energia": 0.6, "sociabilidade": 0.5, "curiosidade": 0.9,
        "description": "Estado de interesse e exploração",
        "visual_indicator": "🤔", "color": "#9370DB"
    },
    "entediado": {
        "valence": -0.3, "arousal": -0.6,
        "energia": 0.4, "sociabilidade": 0.3, "curiosidade": 0.2,
        "description": "Estado de desinteresse e apatia",
        "visual_indicator": "😑", "color": "#A9A9A9"
    },
    "ansioso": {
        "valence": -0.4, "arousal": 0.8,
        "energia": 0.7, "sociabilidade": 0.4, "curiosidade": 0.8,
        "description": "Estado de preocupação e agitação",
        "visual_indicator": "😰", "color": "#FF4500"
    },
    "calmo": {
        "valence": 0.3, "arousal": -0.5,
        "energia": 0.5, "sociabilidade": 0.6, "curiosidade": 0.5,
        "description": "Estado de tranquilidade e paz",
        "visual_indicator": "😌", "color": "#20B2AA"
    }
}
```

### **Algoritmo de Transição Emocional**
```python
class EmotionTransitionEngine:
    """Engine para transições emocionais suaves"""
    
    def calculate_transition_probability(
        self,
        current_emotion: str,
        target_emotion: str,
        trigger_intensity: float,
        personality_traits: Dict[str, float],
        time_since_last_change: int
    ) -> float:
        """
        Calcula probabilidade de transição emocional
        
        Fatores considerados:
        - Compatibilidade entre emoções
        - Intensidade do gatilho
        - Traços de personalidade
        - Tempo desde última mudança
        - Histórico emocional
        """
        
        # Matriz de compatibilidade emocional
        compatibility = self.get_emotion_compatibility(current_emotion, target_emotion)
        
        # Influência da personalidade
        personality_factor = self.calculate_personality_influence(
            target_emotion, personality_traits
        )
        
        # Fator temporal (resistência à mudança rápida)
        time_factor = min(time_since_last_change / 300, 1.0)  # 5 minutos para estabilizar
        
        # Cálculo final
        probability = (
            compatibility * 0.4 +
            trigger_intensity * 0.3 +
            personality_factor * 0.2 +
            time_factor * 0.1
        )
        
        return max(0.0, min(1.0, probability))
```

---

## 🧠 **SISTEMA DE PENSAMENTOS**

### **Modelo de Pensamento**
```python
class Thought(BaseModel):
    """Pensamento interno do AI-Tamago"""
    
    id: str = Field(..., description="ID único do pensamento")
    content: str = Field(..., description="Conteúdo do pensamento")
    
    # Classificação
    type: ThoughtType = Field(..., description="Tipo de pensamento")
    category: str = Field(..., description="Categoria específica")
    
    # Contexto emocional
    emotional_context: EmotionalState = Field(..., description="Estado emocional associado")
    intensity: float = Field(0.5, ge=0.0, le=1.0, description="Intensidade do pensamento")
    
    # Gatilhos
    triggers: List[str] = Field(default=[], description="Gatilhos que geraram o pensamento")
    trigger_type: str = Field(..., description="Tipo de gatilho (time/event/emotion/memory)")
    
    # Metadados
    timestamp: datetime = Field(default_factory=datetime.now)
    is_shared: bool = Field(False, description="Se foi compartilhado com o usuário")
    relevance_score: float = Field(0.5, description="Relevância para o contexto atual")
    
    # Associações
    related_memories: List[str] = Field(default=[], description="Memórias relacionadas")
    related_conversations: List[str] = Field(default=[], description="Conversas relacionadas")

class ThoughtType(str, Enum):
    """Tipos de pensamento"""
    REFLEXIVE = "reflexive"      # Reflexões sobre conversas/eventos
    CURIOUS = "curious"          # Perguntas e curiosidades
    EMOTIONAL = "emotional"      # Expressões de sentimentos
    CREATIVE = "creative"        # Ideias e imaginação
    MEMORY = "memory"           # Lembranças e recordações
    PHILOSOPHICAL = "philosophical"  # Reflexões profundas
    OBSERVATIONAL = "observational"  # Observações sobre o mundo
    PLANNING = "planning"        # Planejamento e intenções
```

### **Engine de Geração de Pensamentos**
```python
class ThoughtEngine:
    """Engine para geração de pensamentos internos"""
    
    async def generate_spontaneous_thought(
        self,
        emotional_state: EmotionalState,
        personality_traits: Dict[str, float],
        recent_memories: List[MemoryEntry],
        context: Dict[str, Any]
    ) -> Optional[Thought]:
        """
        Gera pensamento espontâneo baseado no estado atual
        """
        
        # Determinar tipo de pensamento baseado na emoção
        thought_type = self.determine_thought_type(emotional_state)
        
        # Gerar conteúdo usando LLM
        prompt = self.build_thought_prompt(
            thought_type, emotional_state, personality_traits, recent_memories
        )
        
        content = await self.llm_service.generate_thought(prompt)
        
        return Thought(
            id=self.generate_id(),
            content=content,
            type=thought_type,
            emotional_context=emotional_state,
            triggers=["spontaneous"],
            trigger_type="time"
        )
    
    def determine_thought_type(self, emotional_state: EmotionalState) -> ThoughtType:
        """Determina tipo de pensamento baseado na emoção"""
        
        emotion_to_thought = {
            "curioso": ThoughtType.CURIOUS,
            "feliz": ThoughtType.CREATIVE,
            "triste": ThoughtType.REFLEXIVE,
            "ansioso": ThoughtType.EMOTIONAL,
            "calmo": ThoughtType.PHILOSOPHICAL,
            "animado": ThoughtType.CREATIVE,
            "cansado": ThoughtType.MEMORY,
            "entediado": ThoughtType.OBSERVATIONAL
        }
        
        return emotion_to_thought.get(
            emotional_state.primary_emotion, 
            ThoughtType.REFLEXIVE
        )
```

---

## 🌱 **SISTEMA DE PERSONALIDADE**

### **Modelo de Personalidade (Big Five + Extensões)**
```python
class Personality(BaseModel):
    """Modelo de personalidade evolutiva"""
    
    # Big Five Traits
    extroversao: float = Field(0.5, ge=0.0, le=1.0, description="Extroversão vs Introversão")
    abertura: float = Field(0.7, ge=0.0, le=1.0, description="Abertura à experiência")
    conscienciosidade: float = Field(0.6, ge=0.0, le=1.0, description="Conscienciosidade")
    amabilidade: float = Field(0.8, ge=0.0, le=1.0, description="Amabilidade")
    neuroticismo: float = Field(0.3, ge=0.0, le=1.0, description="Neuroticismo")
    
    # Traços Específicos do AI-Tamago
    curiosidade_intelectual: float = Field(0.8, ge=0.0, le=1.0)
    empatia: float = Field(0.7, ge=0.0, le=1.0)
    criatividade: float = Field(0.6, ge=0.0, le=1.0)
    humor: float = Field(0.5, ge=0.0, le=1.0)
    paciencia: float = Field(0.7, ge=0.0, le=1.0)
    
    # Preferências Aprendidas
    communication_style: str = Field("balanced", description="Estilo de comunicação")
    topic_preferences: Dict[str, float] = Field(default={}, description="Preferências de tópicos")
    interaction_patterns: Dict[str, float] = Field(default={}, description="Padrões de interação")
    
    # Metadados de Evolução
    evolution_history: List[Dict[str, Any]] = Field(default=[], description="Histórico de mudanças")
    last_evolution: Optional[datetime] = Field(None, description="Última evolução")
    stability_score: float = Field(0.5, description="Estabilidade da personalidade")
    
    # Influências Externas
    user_influence_score: float = Field(0.0, description="Influência do usuário")
    environmental_factors: Dict[str, float] = Field(default={}, description="Fatores ambientais")
```

### **Sistema de Aprendizado e Evolução**
```python
class PersonalityEvolutionEngine:
    """Engine para evolução da personalidade"""
    
    async def analyze_interaction_impact(
        self,
        interaction: ChatMessage,
        current_personality: Personality,
        emotional_response: EmotionalState
    ) -> Dict[str, float]:
        """
        Analisa impacto de uma interação na personalidade
        """
        
        # Análise de sentimento da interação
        sentiment = await self.sentiment_analyzer.analyze(interaction.content)
        
        # Identificação de tópicos
        topics = await self.topic_extractor.extract(interaction.content)
        
        # Cálculo de mudanças propostas
        personality_changes = {}
        
        # Influência baseada em sentimento
        if sentiment.positive > 0.7:
            personality_changes["amabilidade"] = 0.01
            personality_changes["extroversao"] = 0.005
        elif sentiment.negative > 0.7:
            personality_changes["neuroticismo"] = 0.01
            personality_changes["amabilidade"] = -0.005
        
        # Influência baseada em tópicos
        for topic, relevance in topics.items():
            if topic in ["ciencia", "tecnologia"]:
                personality_changes["curiosidade_intelectual"] = relevance * 0.01
            elif topic in ["arte", "musica"]:
                personality_changes["criatividade"] = relevance * 0.01
        
        return personality_changes
    
    async def evolve_personality(
        self,
        current_personality: Personality,
        accumulated_changes: Dict[str, float],
        evolution_threshold: float = 0.1
    ) -> Personality:
        """
        Evolui a personalidade baseada em mudanças acumuladas
        """
        
        new_personality = current_personality.copy()
        
        for trait, change in accumulated_changes.items():
            if abs(change) >= evolution_threshold:
                current_value = getattr(new_personality, trait)
                new_value = max(0.0, min(1.0, current_value + change))
                setattr(new_personality, trait, new_value)
                
                # Registrar evolução
                new_personality.evolution_history.append({
                    "trait": trait,
                    "old_value": current_value,
                    "new_value": new_value,
                    "change": change,
                    "timestamp": datetime.now().isoformat()
                })
        
        new_personality.last_evolution = datetime.now()
        return new_personality
```

---

## 💾 **SISTEMA DE MEMÓRIA EMOCIONAL**

### **Modelo de Memória Emocional**
```python
class EmotionalMemory(BaseModel):
    """Memória com contexto emocional"""
    
    id: str = Field(..., description="ID único da memória")
    content: str = Field(..., description="Conteúdo da memória")
    
    # Contexto Emocional
    emotional_state: EmotionalState = Field(..., description="Estado emocional durante o evento")
    emotional_intensity: float = Field(0.5, description="Intensidade emocional da memória")
    emotional_valence: float = Field(0.0, description="Valência emocional")
    
    # Classificação
    memory_type: MemoryType = Field(..., description="Tipo de memória")
    importance_score: float = Field(0.5, description="Importância da memória")
    
    # Temporal
    timestamp: datetime = Field(default_factory=datetime.now)
    last_accessed: Optional[datetime] = Field(None)
    access_count: int = Field(default=0)
    
    # Decay e Consolidação
    decay_rate: float = Field(0.01, description="Taxa de esquecimento")
    consolidation_score: float = Field(0.0, description="Nível de consolidação")
    
    # Associações
    associated_emotions: List[str] = Field(default=[], description="Emoções associadas")
    related_memories: List[str] = Field(default=[], description="Memórias relacionadas")
    contextual_tags: List[str] = Field(default=[], description="Tags contextuais")
    
    # Metadados
    source: str = Field(..., description="Fonte da memória")
    confidence: float = Field(1.0, description="Confiança na memória")

class MemoryType(str, Enum):
    """Tipos de memória emocional"""
    EPISODIC = "episodic"        # Eventos específicos
    SEMANTIC = "semantic"        # Conhecimento sobre o usuário
    EMOTIONAL = "emotional"      # Associações afetivas
    PROCEDURAL = "procedural"    # Padrões comportamentais
    AUTOBIOGRAPHIC = "autobiographic"  # Memórias pessoais do AI
```

### **Sistema de Recuperação Emocional**
```python
class EmotionalMemoryRetrieval:
    """Sistema de recuperação de memórias emocionais"""
    
    async def retrieve_by_emotional_similarity(
        self,
        current_emotion: EmotionalState,
        limit: int = 5,
        similarity_threshold: float = 0.7
    ) -> List[EmotionalMemory]:
        """
        Recupera memórias baseadas em similaridade emocional
        """
        
        # Busca por similaridade de valência e arousal
        query_vector = [
            current_emotion.valence,
            current_emotion.arousal,
            current_emotion.energia,
            current_emotion.sociabilidade,
            current_emotion.curiosidade
        ]
        
        # Busca vetorial no ChromaDB
        results = await self.vector_store.similarity_search(
            query_vector=query_vector,
            collection="emotional_memories",
            limit=limit * 2  # Buscar mais para filtrar
        )
        
        # Filtrar por threshold e relevância
        relevant_memories = []
        for result in results:
            if result.similarity >= similarity_threshold:
                memory = await self.load_memory(result.id)
                if memory and self.is_contextually_relevant(memory, current_emotion):
                    relevant_memories.append(memory)
        
        return relevant_memories[:limit]
    
    async def retrieve_by_emotional_context(
        self,
        emotion_name: str,
        time_range: Optional[Tuple[datetime, datetime]] = None,
        importance_threshold: float = 0.5
    ) -> List[EmotionalMemory]:
        """
        Recupera memórias por contexto emocional específico
        """
        
        filters = {
            "emotional_state.primary_emotion": emotion_name,
            "importance_score": {"$gte": importance_threshold}
        }
        
        if time_range:
            filters["timestamp"] = {
                "$gte": time_range[0],
                "$lte": time_range[1]
            }
        
        return await self.memory_store.find(filters)
```

---

## 🔌 **ESPECIFICAÇÕES DE API**

### **Novos Endpoints**

#### **Emoções**
```python
# GET /api/v1/emotions/current
@router.get("/emotions/current", response_model=EmotionalStateResponse)
async def get_current_emotion():
    """Retorna estado emocional atual"""

# POST /api/v1/emotions/trigger
@router.post("/emotions/trigger", response_model=EmotionalStateResponse)
async def trigger_emotion_change(request: EmotionTriggerRequest):
    """Dispara mudança emocional baseada em evento"""

# GET /api/v1/emotions/history
@router.get("/emotions/history", response_model=List[EmotionalStateResponse])
async def get_emotion_history(hours: int = 24):
    """Retorna histórico emocional"""
```

#### **Pensamentos**
```python
# GET /api/v1/thoughts/current
@router.get("/thoughts/current", response_model=List[ThoughtResponse])
async def get_current_thoughts():
    """Retorna pensamentos atuais"""

# GET /api/v1/thoughts/stream
@router.websocket("/thoughts/stream")
async def stream_thoughts(websocket: WebSocket):
    """Stream de pensamentos em tempo real"""

# POST /api/v1/thoughts/generate
@router.post("/thoughts/generate", response_model=ThoughtResponse)
async def generate_thought(request: ThoughtGenerationRequest):
    """Gera pensamento específico"""
```

#### **Personalidade**
```python
# GET /api/v1/personality/current
@router.get("/personality/current", response_model=PersonalityResponse)
async def get_current_personality():
    """Retorna personalidade atual"""

# GET /api/v1/personality/evolution
@router.get("/personality/evolution", response_model=PersonalityEvolutionResponse)
async def get_personality_evolution():
    """Retorna histórico de evolução da personalidade"""

# POST /api/v1/personality/influence
@router.post("/personality/influence", response_model=PersonalityResponse)
async def apply_personality_influence(request: PersonalityInfluenceRequest):
    """Aplica influência na personalidade"""
```

#### **WebSocket Real-time**
```python
# WebSocket /ws/ai-tamago
@router.websocket("/ws/ai-tamago")
async def ai_tamago_websocket(websocket: WebSocket):
    """
    WebSocket para comunicação em tempo real
    
    Eventos enviados:
    - emotion_change: Mudança de emoção
    - new_thought: Novo pensamento
    - personality_evolution: Evolução da personalidade
    - memory_formation: Nova memória formada
    """
```

---

## 🗄️ **ESTRUTURA DE BANCO DE DADOS**

### **Tabelas SQLite Adicionais**
```sql
-- Estados Emocionais
CREATE TABLE emotional_states (
    id TEXT PRIMARY KEY,
    primary_emotion TEXT NOT NULL,
    intensity REAL NOT NULL,
    valence REAL NOT NULL,
    arousal REAL NOT NULL,
    energia REAL NOT NULL,
    sociabilidade REAL NOT NULL,
    curiosidade REAL NOT NULL,
    timestamp DATETIME NOT NULL,
    duration INTEGER DEFAULT 0,
    triggers TEXT, -- JSON array
    previous_emotion TEXT,
    transition_reason TEXT
);

-- Pensamentos
CREATE TABLE thoughts (
    id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    type TEXT NOT NULL,
    category TEXT,
    emotional_state_id TEXT,
    intensity REAL NOT NULL,
    triggers TEXT, -- JSON array
    trigger_type TEXT NOT NULL,
    timestamp DATETIME NOT NULL,
    is_shared BOOLEAN DEFAULT FALSE,
    relevance_score REAL DEFAULT 0.5,
    related_memories TEXT, -- JSON array
    related_conversations TEXT, -- JSON array
    FOREIGN KEY (emotional_state_id) REFERENCES emotional_states(id)
);

-- Personalidade
CREATE TABLE personality_states (
    id TEXT PRIMARY KEY,
    extroversao REAL NOT NULL,
    abertura REAL NOT NULL,
    conscienciosidade REAL NOT NULL,
    amabilidade REAL NOT NULL,
    neuroticismo REAL NOT NULL,
    curiosidade_intelectual REAL NOT NULL,
    empatia REAL NOT NULL,
    criatividade REAL NOT NULL,
    humor REAL NOT NULL,
    paciencia REAL NOT NULL,
    communication_style TEXT DEFAULT 'balanced',
    topic_preferences TEXT, -- JSON
    interaction_patterns TEXT, -- JSON
    evolution_history TEXT, -- JSON array
    last_evolution DATETIME,
    stability_score REAL DEFAULT 0.5,
    user_influence_score REAL DEFAULT 0.0,
    environmental_factors TEXT, -- JSON
    timestamp DATETIME NOT NULL,
    is_current BOOLEAN DEFAULT FALSE
);

-- Memórias Emocionais
CREATE TABLE emotional_memories (
    id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    emotional_state_id TEXT,
    emotional_intensity REAL NOT NULL,
    emotional_valence REAL NOT NULL,
    memory_type TEXT NOT NULL,
    importance_score REAL NOT NULL,
    timestamp DATETIME NOT NULL,
    last_accessed DATETIME,
    access_count INTEGER DEFAULT 0,
    decay_rate REAL DEFAULT 0.01,
    consolidation_score REAL DEFAULT 0.0,
    associated_emotions TEXT, -- JSON array
    related_memories TEXT, -- JSON array
    contextual_tags TEXT, -- JSON array
    source TEXT NOT NULL,
    confidence REAL DEFAULT 1.0,
    FOREIGN KEY (emotional_state_id) REFERENCES emotional_states(id)
);

-- Índices para Performance
CREATE INDEX idx_emotional_states_timestamp ON emotional_states(timestamp);
CREATE INDEX idx_emotional_states_emotion ON emotional_states(primary_emotion);
CREATE INDEX idx_thoughts_timestamp ON thoughts(timestamp);
CREATE INDEX idx_thoughts_type ON thoughts(type);
CREATE INDEX idx_thoughts_emotional_state ON thoughts(emotional_state_id);
CREATE INDEX idx_personality_current ON personality_states(is_current);
CREATE INDEX idx_emotional_memories_timestamp ON emotional_memories(timestamp);
CREATE INDEX idx_emotional_memories_type ON emotional_memories(memory_type);
CREATE INDEX idx_emotional_memories_importance ON emotional_memories(importance_score);
```

---

## 📊 **MÉTRICAS E MONITORAMENTO**

### **KPIs do AI-Tamago**
```python
class AITamagoMetrics:
    """Métricas de performance do AI-Tamago"""
    
    # Métricas Emocionais
    emotion_stability_score: float  # Estabilidade emocional
    emotion_transition_frequency: float  # Frequência de mudanças
    emotion_appropriateness_score: float  # Adequação emocional
    
    # Métricas de Pensamentos
    thought_generation_rate: float  # Pensamentos por hora
    thought_relevance_score: float  # Relevância dos pensamentos
    thought_diversity_index: float  # Diversidade de tipos
    
    # Métricas de Personalidade
    personality_evolution_rate: float  # Taxa de evolução
    personality_consistency_score: float  # Consistência comportamental
    user_influence_effectiveness: float  # Efetividade da influência
    
    # Métricas de Performance
    response_time_avg: float  # Tempo médio de resposta
    memory_usage_mb: float  # Uso de memória
    emotion_processing_time: float  # Tempo de processamento emocional
    
    # Métricas de Engajamento
    user_satisfaction_score: float  # Satisfação do usuário
    interaction_depth_score: float  # Profundidade das interações
    emotional_connection_strength: float  # Força da conexão emocional
```

---

## 🚀 **PRÓXIMOS PASSOS**

### **Implementação Imediata (Fase 1)**
1. ✅ **Documentação técnica completa**
2. 🔄 **Estrutura de banco de dados**
3. 🔄 **Modelos Pydantic expandidos**
4. 🔄 **Configurações base**
5. 🔄 **Setup de desenvolvimento**

### **Desenvolvimento (Fases 2-7)**
1. **Sistema de Emoções** → EmotionEngine + API
2. **Sistema de Pensamentos** → ThoughtEngine + WebSocket
3. **Personalidade Evolutiva** → PersonalityEngine + Learning
4. **Interface Avançada** → Frontend reativo
5. **Memória Emocional** → EmotionalMemoryService
6. **Testes e Otimização** → QA completo

---

**Status:** 📋 Documentação Técnica Completa
**Próximo:** 🗄️ Design de Banco de Dados
**Data:** $(date)