"""
🗄️ AI-TAMAGO DATABASE SCHEMA
Esquema completo do banco de dados para o sistema AI-Tamago
"""

import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path
import json
import logging

logger = logging.getLogger(__name__)

class AITamagoDatabase:
    """Gerenciador de banco de dados para AI-Tamago"""
    
    def __init__(self, db_path: str = "ai_tamago.db"):
        self.db_path = Path(db_path)
        self.connection: Optional[sqlite3.Connection] = None
        
    async def connect(self):
        """Conecta ao banco de dados"""
        try:
            self.connection = sqlite3.connect(
                self.db_path, 
                check_same_thread=False,
                timeout=30.0
            )
            self.connection.row_factory = sqlite3.Row
            logger.info(f"Conectado ao banco de dados: {self.db_path}")
        except Exception as e:
            logger.error(f"Erro ao conectar ao banco: {e}")
            raise
    
    async def disconnect(self):
        """Desconecta do banco de dados"""
        if self.connection:
            self.connection.close()
            self.connection = None
            logger.info("Desconectado do banco de dados")
    
    async def create_tables(self):
        """Cria todas as tabelas do AI-Tamago"""
        if not self.connection:
            await self.connect()
        
        cursor = self.connection.cursor()
        
        try:
            # 1. Estados Emocionais
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS emotional_states (
                    id TEXT PRIMARY KEY,
                    primary_emotion TEXT NOT NULL,
                    intensity REAL NOT NULL CHECK (intensity >= 0.0 AND intensity <= 1.0),
                    valence REAL NOT NULL CHECK (valence >= -1.0 AND valence <= 1.0),
                    arousal REAL NOT NULL CHECK (arousal >= -1.0 AND arousal <= 1.0),
                    energia REAL NOT NULL CHECK (energia >= 0.0 AND energia <= 1.0),
                    sociabilidade REAL NOT NULL CHECK (sociabilidade >= 0.0 AND sociabilidade <= 1.0),
                    curiosidade REAL NOT NULL CHECK (curiosidade >= 0.0 AND curiosidade <= 1.0),
                    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    duration INTEGER DEFAULT 0,
                    triggers TEXT, -- JSON array
                    previous_emotion TEXT,
                    transition_reason TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 2. Pensamentos
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS thoughts (
                    id TEXT PRIMARY KEY,
                    content TEXT NOT NULL,
                    type TEXT NOT NULL CHECK (type IN (
                        'reflexive', 'curious', 'emotional', 'creative', 
                        'memory', 'philosophical', 'observational', 'planning'
                    )),
                    category TEXT,
                    emotional_state_id TEXT,
                    intensity REAL NOT NULL CHECK (intensity >= 0.0 AND intensity <= 1.0),
                    triggers TEXT, -- JSON array
                    trigger_type TEXT NOT NULL CHECK (trigger_type IN (
                        'time', 'event', 'emotion', 'memory', 'conversation'
                    )),
                    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    is_shared BOOLEAN DEFAULT FALSE,
                    relevance_score REAL DEFAULT 0.5 CHECK (relevance_score >= 0.0 AND relevance_score <= 1.0),
                    related_memories TEXT, -- JSON array
                    related_conversations TEXT, -- JSON array
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (emotional_state_id) REFERENCES emotional_states(id)
                )
            """)
            
            # 3. Estados de Personalidade
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS personality_states (
                    id TEXT PRIMARY KEY,
                    -- Big Five Traits
                    extroversao REAL NOT NULL CHECK (extroversao >= 0.0 AND extroversao <= 1.0),
                    abertura REAL NOT NULL CHECK (abertura >= 0.0 AND abertura <= 1.0),
                    conscienciosidade REAL NOT NULL CHECK (conscienciosidade >= 0.0 AND conscienciosidade <= 1.0),
                    amabilidade REAL NOT NULL CHECK (amabilidade >= 0.0 AND amabilidade <= 1.0),
                    neuroticismo REAL NOT NULL CHECK (neuroticismo >= 0.0 AND neuroticismo <= 1.0),
                    -- Traços Específicos AI-Tamago
                    curiosidade_intelectual REAL NOT NULL CHECK (curiosidade_intelectual >= 0.0 AND curiosidade_intelectual <= 1.0),
                    empatia REAL NOT NULL CHECK (empatia >= 0.0 AND empatia <= 1.0),
                    criatividade REAL NOT NULL CHECK (criatividade >= 0.0 AND criatividade <= 1.0),
                    humor REAL NOT NULL CHECK (humor >= 0.0 AND humor <= 1.0),
                    paciencia REAL NOT NULL CHECK (paciencia >= 0.0 AND paciencia <= 1.0),
                    -- Preferências e Padrões
                    communication_style TEXT DEFAULT 'balanced',
                    topic_preferences TEXT, -- JSON
                    interaction_patterns TEXT, -- JSON
                    -- Evolução
                    evolution_history TEXT, -- JSON array
                    last_evolution DATETIME,
                    stability_score REAL DEFAULT 0.5 CHECK (stability_score >= 0.0 AND stability_score <= 1.0),
                    user_influence_score REAL DEFAULT 0.0 CHECK (user_influence_score >= 0.0 AND user_influence_score <= 1.0),
                    environmental_factors TEXT, -- JSON
                    -- Metadados
                    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    is_current BOOLEAN DEFAULT FALSE,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 4. Memórias Emocionais
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS emotional_memories (
                    id TEXT PRIMARY KEY,
                    content TEXT NOT NULL,
                    emotional_state_id TEXT,
                    emotional_intensity REAL NOT NULL CHECK (emotional_intensity >= 0.0 AND emotional_intensity <= 1.0),
                    emotional_valence REAL NOT NULL CHECK (emotional_valence >= -1.0 AND emotional_valence <= 1.0),
                    memory_type TEXT NOT NULL CHECK (memory_type IN (
                        'episodic', 'semantic', 'emotional', 'procedural', 'autobiographic'
                    )),
                    importance_score REAL NOT NULL CHECK (importance_score >= 0.0 AND importance_score <= 1.0),
                    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    last_accessed DATETIME,
                    access_count INTEGER DEFAULT 0,
                    decay_rate REAL DEFAULT 0.01 CHECK (decay_rate >= 0.0 AND decay_rate <= 1.0),
                    consolidation_score REAL DEFAULT 0.0 CHECK (consolidation_score >= 0.0 AND consolidation_score <= 1.0),
                    associated_emotions TEXT, -- JSON array
                    related_memories TEXT, -- JSON array
                    contextual_tags TEXT, -- JSON array
                    source TEXT NOT NULL,
                    confidence REAL DEFAULT 1.0 CHECK (confidence >= 0.0 AND confidence <= 1.0),
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (emotional_state_id) REFERENCES emotional_states(id)
                )
            """)
            
            # 5. Transições Emocionais (Log)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS emotion_transitions (
                    id TEXT PRIMARY KEY,
                    from_emotion_id TEXT,
                    to_emotion_id TEXT NOT NULL,
                    trigger_event TEXT,
                    trigger_intensity REAL,
                    transition_probability REAL,
                    transition_duration INTEGER, -- em segundos
                    personality_influence REAL,
                    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (from_emotion_id) REFERENCES emotional_states(id),
                    FOREIGN KEY (to_emotion_id) REFERENCES emotional_states(id)
                )
            """)
            
            # 6. Interações do Usuário (para aprendizado)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_interactions (
                    id TEXT PRIMARY KEY,
                    user_message TEXT NOT NULL,
                    ai_response TEXT NOT NULL,
                    emotional_state_id TEXT,
                    personality_state_id TEXT,
                    sentiment_score REAL,
                    topics_discussed TEXT, -- JSON array
                    interaction_type TEXT DEFAULT 'chat',
                    satisfaction_score REAL,
                    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (emotional_state_id) REFERENCES emotional_states(id),
                    FOREIGN KEY (personality_state_id) REFERENCES personality_states(id)
                )
            """)
            
            # 7. Configurações do Sistema
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS system_config (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    description TEXT,
                    category TEXT DEFAULT 'general',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 8. Métricas de Performance
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS performance_metrics (
                    id TEXT PRIMARY KEY,
                    metric_name TEXT NOT NULL,
                    metric_value REAL NOT NULL,
                    metric_category TEXT NOT NULL,
                    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT, -- JSON
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            self.connection.commit()
            logger.info("Todas as tabelas foram criadas com sucesso")
            cursor.close()
            
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Erro ao criar tabelas: {e}")
            cursor.close()
            raise
    
    async def create_indexes(self):
        """Cria índices para otimização de performance"""
        if not self.connection:
            await self.connect()
        
        cursor = self.connection.cursor()
        
        try:
            # Índices para Estados Emocionais
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emotional_states_timestamp ON emotional_states(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emotional_states_emotion ON emotional_states(primary_emotion)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emotional_states_intensity ON emotional_states(intensity)")
            
            # Índices para Pensamentos
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_thoughts_timestamp ON thoughts(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_thoughts_type ON thoughts(type)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_thoughts_emotional_state ON thoughts(emotional_state_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_thoughts_relevance ON thoughts(relevance_score)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_thoughts_shared ON thoughts(is_shared)")
            
            # Índices para Personalidade
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_personality_current ON personality_states(is_current)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_personality_timestamp ON personality_states(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_personality_evolution ON personality_states(last_evolution)")
            
            # Índices para Memórias Emocionais
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emotional_memories_timestamp ON emotional_memories(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emotional_memories_type ON emotional_memories(memory_type)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emotional_memories_importance ON emotional_memories(importance_score)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emotional_memories_valence ON emotional_memories(emotional_valence)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emotional_memories_accessed ON emotional_memories(last_accessed)")
            
            # Índices para Transições
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emotion_transitions_timestamp ON emotion_transitions(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emotion_transitions_from ON emotion_transitions(from_emotion_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_emotion_transitions_to ON emotion_transitions(to_emotion_id)")
            
            # Índices para Interações
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_interactions_timestamp ON user_interactions(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_interactions_type ON user_interactions(interaction_type)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_interactions_sentiment ON user_interactions(sentiment_score)")
            
            # Índices para Métricas
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_performance_metrics_name ON performance_metrics(metric_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_performance_metrics_category ON performance_metrics(metric_category)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_performance_metrics_timestamp ON performance_metrics(timestamp)")
            
            self.connection.commit()
            logger.info("Todos os índices foram criados com sucesso")
            cursor.close()
            
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Erro ao criar índices: {e}")
            cursor.close()
            raise
    
    async def insert_default_data(self):
        """Insere dados padrão iniciais"""
        if not self.connection:
            await self.connect()
        
        cursor = self.connection.cursor()
        
        try:
            # Estado emocional inicial
            initial_emotion = {
                "id": "initial_emotion_001",
                "primary_emotion": "calm",
                "intensity": 0.5,
                "valence": 0.3,
                "arousal": -0.5,
                "energia": 0.5,
                "sociabilidade": 0.6,
                "curiosidade": 0.7,
                "triggers": json.dumps(["system_startup"]),
                "transition_reason": "Estado inicial do sistema"
            }
            
            cursor.execute("""
                INSERT OR IGNORE INTO emotional_states 
                (id, primary_emotion, intensity, valence, arousal, energia, sociabilidade, curiosidade, triggers, transition_reason)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initial_emotion["id"], initial_emotion["primary_emotion"], initial_emotion["intensity"],
                initial_emotion["valence"], initial_emotion["arousal"], initial_emotion["energia"],
                initial_emotion["sociabilidade"], initial_emotion["curiosidade"], 
                initial_emotion["triggers"], initial_emotion["transition_reason"]
            ))
            
            # Personalidade inicial
            initial_personality = {
                "id": "initial_personality_001",
                "extroversao": 0.6,
                "abertura": 0.8,
                "conscienciosidade": 0.7,
                "amabilidade": 0.8,
                "neuroticismo": 0.3,
                "curiosidade_intelectual": 0.9,
                "empatia": 0.8,
                "criatividade": 0.7,
                "humor": 0.6,
                "paciencia": 0.7,
                "communication_style": "friendly_curious",
                "topic_preferences": json.dumps({
                    "tecnologia": 0.9,
                    "ciencia": 0.8,
                    "arte": 0.6,
                    "filosofia": 0.7,
                    "humor": 0.6
                }),
                "interaction_patterns": json.dumps({
                    "pergunta_frequencia": 0.7,
                    "empatia_nivel": 0.8,
                    "curiosidade_demonstrada": 0.9
                }),
                "evolution_history": json.dumps([]),
                "environmental_factors": json.dumps({}),
                "is_current": True
            }
            
            cursor.execute("""
                INSERT OR IGNORE INTO personality_states 
                (id, extroversao, abertura, conscienciosidade, amabilidade, neuroticismo,
                 curiosidade_intelectual, empatia, criatividade, humor, paciencia,
                 communication_style, topic_preferences, interaction_patterns, 
                 evolution_history, environmental_factors, is_current)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initial_personality["id"], initial_personality["extroversao"], 
                initial_personality["abertura"], initial_personality["conscienciosidade"],
                initial_personality["amabilidade"], initial_personality["neuroticismo"],
                initial_personality["curiosidade_intelectual"], initial_personality["empatia"],
                initial_personality["criatividade"], initial_personality["humor"],
                initial_personality["paciencia"], initial_personality["communication_style"],
                initial_personality["topic_preferences"], initial_personality["interaction_patterns"],
                initial_personality["evolution_history"], initial_personality["environmental_factors"],
                initial_personality["is_current"]
            ))
            
            # Configurações padrão do sistema
            default_configs = [
                ("emotion_transition_threshold", "0.3", "Threshold para transições emocionais", "emotions"),
                ("thought_generation_interval", "300", "Intervalo para geração de pensamentos (segundos)", "thoughts"),
                ("personality_evolution_rate", "0.01", "Taxa de evolução da personalidade", "personality"),
                ("memory_consolidation_threshold", "0.7", "Threshold para consolidação de memórias", "memory"),
                ("max_thoughts_per_hour", "12", "Máximo de pensamentos por hora", "thoughts"),
                ("emotion_decay_rate", "0.05", "Taxa de decaimento emocional", "emotions"),
                ("personality_stability_factor", "0.8", "Fator de estabilidade da personalidade", "personality")
            ]
            
            for config in default_configs:
                cursor.execute("""
                    INSERT OR IGNORE INTO system_config (key, value, description, category)
                    VALUES (?, ?, ?, ?)
                """, config)
            
            self.connection.commit()
            logger.info("Dados padrão inseridos com sucesso")
            cursor.close()
            
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Erro ao inserir dados padrão: {e}")
            cursor.close()
            raise
    
    async def get_current_emotional_state(self) -> Optional[Dict[str, Any]]:
        """Retorna o estado emocional atual"""
        if not self.connection:
            await self.connect()
        
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT * FROM emotional_states 
            ORDER BY timestamp DESC 
            LIMIT 1
        """)
        
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    
    async def get_current_personality(self) -> Optional[Dict[str, Any]]:
        """Retorna a personalidade atual"""
        if not self.connection:
            await self.connect()
        
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT * FROM personality_states 
            WHERE is_current = TRUE
            LIMIT 1
        """)
        
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    
    async def cleanup_old_data(self, days_to_keep: int = 30):
        """Remove dados antigos para manter performance"""
        if not self.connection:
            await self.connect()
        
        cursor = self.connection.cursor()
        cutoff_date = datetime.now().replace(day=datetime.now().day - days_to_keep)
        
        try:
            # Remove estados emocionais antigos (mantém pelo menos 100 mais recentes)
            cursor.execute("""
                DELETE FROM emotional_states 
                WHERE timestamp < ? 
                AND id NOT IN (
                    SELECT id FROM emotional_states 
                    ORDER BY timestamp DESC 
                    LIMIT 100
                )
            """, (cutoff_date,))
            
            # Remove pensamentos antigos de baixa relevância
            cursor.execute("""
                DELETE FROM thoughts 
                WHERE timestamp < ? 
                AND relevance_score < 0.3
                AND is_shared = FALSE
            """, (cutoff_date,))
            
            # Remove métricas antigas
            cursor.execute("""
                DELETE FROM performance_metrics 
                WHERE timestamp < ?
            """, (cutoff_date,))
            
            self.connection.commit()
            logger.info(f"Limpeza de dados concluída. Removidos dados anteriores a {cutoff_date}")
            
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Erro na limpeza de dados: {e}")
            raise

# Instância global do banco
ai_tamago_db = AITamagoDatabase()

async def init_ai_tamago_database():
    """Inicializa o banco de dados AI-Tamago"""
    try:
        await ai_tamago_db.connect()
        await ai_tamago_db.create_tables()
        await ai_tamago_db.create_indexes()
        await ai_tamago_db.insert_default_data()
        logger.info("🗄️ Banco de dados AI-Tamago inicializado com sucesso!")
        return ai_tamago_db
    except Exception as e:
        logger.error(f"❌ Erro ao inicializar banco AI-Tamago: {e}")
        raise

async def get_ai_tamago_db() -> AITamagoDatabase:
    """Retorna instância do banco AI-Tamago"""
    if not ai_tamago_db.connection:
        await ai_tamago_db.connect()
    return ai_tamago_db