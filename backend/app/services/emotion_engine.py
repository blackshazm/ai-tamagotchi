"""
🧠 EMOTION ENGINE
Motor de processamento emocional para AI-Tamago
"""

import asyncio
import json
import math
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from uuid import uuid4

from ..models.ai_tamago_schemas import (
    EmotionType, EmotionIntensity, EmotionTrigger,
    EmotionalState, EmotionTriggerRequest
)
from ..core.database_schema import AITamagoDatabase


class EmotionEngine:
    """Motor de processamento emocional do AI-Tamago"""
    
    def __init__(self, database: Optional[AITamagoDatabase] = None):
        self.database = database or AITamagoDatabase()
        self.db = self.database  # Alias para compatibilidade
        self.current_state: Optional[EmotionalState] = None
        self.emotion_history: List[EmotionalState] = []
        self.decay_rate = 0.1  # Taxa de decaimento emocional
        self.last_update = datetime.now()
    
    async def get_current_emotional_state(self) -> Optional[EmotionalState]:
        """Retorna o estado emocional atual"""
        if not self.current_state:
            self.current_state = await self._load_current_state()
        return self.current_state
    
    async def initialize(self) -> None:
        """Inicializa o motor emocional"""
        await self.db.connect()
        await self.db.create_tables()
        
        # Carregar estado emocional atual
        self.current_state = await self._load_current_state()
        
        if not self.current_state:
            # Criar estado inicial
            self.current_state = EmotionalState(
                primary_emotion=EmotionType.CURIOSITY,
                primary_intensity=0.5,
                valence=0.2,
                arousal=0.3,
                dominance=0.4,
                secondary_emotions={},
                confidence=0.8,
                context={"source": "initialization"},
                trigger=EmotionTrigger.SYSTEM_EVENT
            )
            await self._save_emotional_state(self.current_state)
    
    async def process_trigger(self, trigger: EmotionTriggerRequest) -> EmotionalState:
        """Processa um gatilho emocional e atualiza o estado"""
        
        # Aplicar decaimento temporal primeiro
        await self._apply_temporal_decay()
        
        # Calcular nova intensidade baseada no trigger
        new_intensity = self._calculate_new_intensity(trigger)
        
        # Determinar emoção primária
        primary_emotion = self._determine_primary_emotion(trigger)
        
        # Calcular dimensões emocionais
        dimensions = self._calculate_emotional_dimensions(primary_emotion, new_intensity, trigger)
        
        # Calcular emoções secundárias
        secondary_emotions = self._calculate_secondary_emotions(trigger)
        
        # Criar novo estado emocional
        new_state = EmotionalState(
            primary_emotion=primary_emotion,
            primary_intensity=new_intensity,
            valence=dimensions.get("valence", 0.0),
            arousal=dimensions.get("arousal", 0.0),
            dominance=dimensions.get("dominance", 0.0),
            secondary_emotions=secondary_emotions,
            confidence=0.8,
            trigger=trigger.trigger_event,
            context={
                "trigger_type": trigger.trigger_event.value,
                "trigger_intensity": trigger.intensity,
                "previous_emotion": self.current_state.primary_emotion.value if self.current_state else None
            }
        )
        
        # Salvar transição emocional
        if self.current_state:
            await self._save_emotion_transition(self.current_state, new_state, trigger)
        
        # Atualizar estado atual
        self.current_state = new_state
        await self._save_emotional_state(new_state)
        
        # Adicionar ao histórico
        self.emotion_history.append(new_state)
        
        # Limitar histórico
        if len(self.emotion_history) > 100:
            self.emotion_history = self.emotion_history[-100:]
        
        return new_state
    
    async def get_current_state(self) -> Optional[EmotionalState]:
        """Retorna o estado emocional atual"""
        if not self.current_state:
            await self.initialize()
        
        # Aplicar decaimento temporal
        await self._apply_temporal_decay()
        
        return self.current_state
    
    async def get_current_emotional_state(self) -> Optional[EmotionalState]:
        """Alias para get_current_state() - compatibilidade com testes"""
        return await self.get_current_state()
    
    async def process_emotion_trigger(
        self,
        trigger_event: EmotionTrigger,
        trigger_intensity: float,
        context: Optional[Dict[str, Any]] = None,
        user_input: Optional[str] = None
    ) -> Dict[str, Any]:
        """Processa gatilho emocional - compatibilidade com testes"""
        
        # Converter para EmotionTriggerRequest
        trigger_request = EmotionTriggerRequest(
            trigger_event=trigger_event,
            intensity=trigger_intensity,
            context=context or {},
            user_input=user_input or "test"
        )
        
        # Processar usando método principal
        new_state = await self.process_trigger(trigger_request)
        
        # Retornar no formato esperado pelos testes
        return {
            "primary_emotion": new_state.primary_emotion.value,
            "primary_intensity": new_state.primary_intensity,
            "trigger": trigger_event.value,
            "timestamp": new_state.timestamp.isoformat(),
            "context": new_state.context
        }
    
    async def get_emotion_history(
        self, 
        limit: int = 50, 
        start_time: Optional[datetime] = None
    ) -> List[EmotionalState]:
        """Retorna histórico de estados emocionais"""
        
        if not self.db.connection:
            await self.db.connect()
        
        cursor = self.db.connection.cursor()
        
        if start_time:
            cursor.execute("""
                SELECT * FROM emotional_states 
                WHERE timestamp >= ?
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (start_time.isoformat(), limit))
        else:
            cursor.execute("""
                SELECT * FROM emotional_states 
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (limit,))
        
        rows = cursor.fetchall()
        history = []
        
        for row in rows:
            state = EmotionalState(
                primary_emotion=EmotionType(row["primary_emotion"]),
                intensity=row["intensity"],
                dimensions=json.loads(row["dimensions"]),
                secondary_emotions=json.loads(row["secondary_emotions"]),
                timestamp=datetime.fromisoformat(row["timestamp"]),
                context=json.loads(row["context"])
            )
            history.append(state)
        
        return history
    
    async def get_emotion_transitions(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Retorna histórico de transições emocionais"""
        
        if not self.db.connection:
            await self.db.connect()
        
        cursor = self.db.connection.cursor()
        cursor.execute("""
            SELECT * FROM emotion_transitions 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        transitions = []
        
        for row in rows:
            transition = {
                "id": row["id"],
                "from_emotion": row["from_emotion"],
                "to_emotion": row["to_emotion"],
                "trigger_type": row["trigger_type"],
                "intensity_change": row["intensity_change"],
                "timestamp": datetime.fromisoformat(row["timestamp"]),
                "context": json.loads(row["context"])
            }
            transitions.append(transition)
        
        return transitions
    
    async def _apply_temporal_decay(self) -> None:
        """Aplica decaimento temporal às emoções"""
        if not self.current_state:
            return
        
        now = datetime.now()
        time_diff = (now - self.last_update).total_seconds() / 60  # minutos
        
        if time_diff > 1:  # Aplicar decaimento a cada minuto
            decay_factor = math.exp(-self.decay_rate * time_diff)
            
            # Aplicar decaimento à intensidade
            new_intensity = max(0.1, self.current_state.primary_intensity * decay_factor)
            
            # Aplicar decaimento às dimensões emocionais
            new_valence = self.current_state.valence * decay_factor
            new_arousal = max(0.0, min(1.0, self.current_state.arousal * decay_factor))
            new_dominance = max(0.0, min(1.0, self.current_state.dominance * decay_factor))
            
            # Atualizar estado
            self.current_state = EmotionalState(
                primary_emotion=self.current_state.primary_emotion,
                primary_intensity=new_intensity,
                valence=max(-1.0, min(1.0, new_valence)),
                arousal=new_arousal,
                dominance=new_dominance,
                secondary_emotions=self.current_state.secondary_emotions,
                confidence=self.current_state.confidence,
                context={"source": "temporal_decay", "decay_factor": decay_factor}
            )
            
            self.last_update = now
            await self._save_emotional_state(self.current_state)
    
    def _calculate_new_intensity(self, trigger: EmotionTriggerRequest) -> float:
        """Calcula nova intensidade emocional"""
        base_intensity = self.current_state.intensity if self.current_state else 0.5
        
        # Fator de influência baseado no tipo de trigger
        influence_factors = {
            "user_interaction": 0.8,
            "system_event": 0.4,
            "memory_recall": 0.6,
            "thought_process": 0.3,
            "external_stimulus": 0.7
        }
        
        influence = influence_factors.get(trigger.trigger_event.value, 0.5)
        
        # Calcular mudança de intensidade
        intensity_change = trigger.intensity * influence
        
        # Aplicar mudança
        new_intensity = base_intensity + intensity_change
        
        # Garantir que está no range [0, 1]
        return max(0.0, min(1.0, new_intensity))
    
    def _determine_primary_emotion(self, trigger: EmotionTriggerRequest) -> EmotionType:
        """Determina a emoção primária baseada no trigger"""
        
        # Mapeamento de contexto para emoções
        context_emotions = {
            "positive_feedback": EmotionType.JOY,
            "negative_feedback": EmotionType.SADNESS,
            "new_information": EmotionType.CURIOSITY,
            "challenge": EmotionType.EXCITEMENT,
            "error": EmotionType.FRUSTRATION,
            "success": EmotionType.PRIDE,
            "uncertainty": EmotionType.ANXIETY,
            "routine": EmotionType.CALM,
            "surprise": EmotionType.SURPRISE,
            "threat": EmotionType.FEAR
        }
        
        # Verificar contexto específico
        for context_key, emotion in context_emotions.items():
            if context_key in trigger.context:
                return emotion
        
        # Fallback baseado na intensidade
        if trigger.intensity > 0.7:
            return EmotionType.EXCITEMENT
        elif trigger.intensity < 0.3:
            return EmotionType.CONTENTMENT
        else:
            return EmotionType.CURIOSITY
    
    def _calculate_emotional_dimensions(
        self, 
        emotion: EmotionType, 
        intensity: float, 
        trigger: EmotionTriggerRequest
    ) -> Dict[str, float]:
        """Calcula dimensões emocionais (valência, arousal, dominância)"""
        
        # Mapeamento base de emoções para dimensões
        # Note: arousal and dominance must be 0.0-1.0, valence can be -1.0 to 1.0
        emotion_dimensions = {
            EmotionType.JOY: {"valence": 0.8, "arousal": 0.6, "dominance": 0.7},
            EmotionType.SADNESS: {"valence": -0.7, "arousal": 0.2, "dominance": 0.3},  # Low arousal instead of negative
            EmotionType.ANGER: {"valence": -0.6, "arousal": 0.8, "dominance": 0.6},
            EmotionType.FEAR: {"valence": -0.8, "arousal": 0.7, "dominance": 0.2},  # Low dominance instead of negative
            EmotionType.SURPRISE: {"valence": 0.2, "arousal": 0.8, "dominance": 0.5},  # Neutral dominance instead of 0
            EmotionType.CURIOSITY: {"valence": 0.4, "arousal": 0.5, "dominance": 0.3},
            EmotionType.EXCITEMENT: {"valence": 0.7, "arousal": 0.9, "dominance": 0.6},
            EmotionType.FRUSTRATION: {"valence": -0.5, "arousal": 0.6, "dominance": 0.2},  # Low dominance instead of negative
            EmotionType.PRIDE: {"valence": 0.8, "arousal": 0.4, "dominance": 0.8},
            EmotionType.CALM: {"valence": 0.3, "arousal": 0.1, "dominance": 0.4}  # Very low arousal instead of negative
        }
        
        base_dims = emotion_dimensions.get(emotion, {"valence": 0.0, "arousal": 0.0, "dominance": 0.0})
        
        # Ajustar pela intensidade
        adjusted_dims = {}
        for dim_name, value in base_dims.items():
            adjusted_value = value * intensity
            
            # Ensure arousal and dominance stay within [0.0, 1.0] bounds
            if dim_name in ["arousal", "dominance"]:
                adjusted_value = max(0.0, min(1.0, adjusted_value))
            # Ensure valence stays within [-1.0, 1.0] bounds
            elif dim_name == "valence":
                adjusted_value = max(-1.0, min(1.0, adjusted_value))
                
            adjusted_dims[dim_name] = adjusted_value
        
        return adjusted_dims
    
    def _calculate_secondary_emotions(self, trigger: EmotionTriggerRequest) -> Dict[EmotionType, float]:
        """Calcula emoções secundárias"""
        secondary = {}
        
        # Baseado no contexto, adicionar emoções secundárias
        if "learning" in trigger.context:
            secondary[EmotionType.CURIOSITY] = 0.3
        
        if "social" in trigger.context:
            secondary[EmotionType.TRUST] = 0.4
        
        if "achievement" in trigger.context:
            secondary[EmotionType.PRIDE] = 0.5
        
        return secondary
    
    async def _save_emotional_state(self, state: EmotionalState) -> None:
        """Salva estado emocional na base de dados"""
        if not self.db.connection:
            await self.db.connect()
        
        cursor = self.db.connection.cursor()
        
        # Extrair dimensões do estado
        valence = state.valence
        arousal = state.arousal
        energia = state.dominance
        
        # Valores padrão para campos não presentes no modelo atual
        sociabilidade = 0.0
        curiosidade = 0.0
        triggers = []
        transition_reason = ""
        previous_emotion = ""
        
        cursor.execute("""
            INSERT INTO emotional_states (
                id, primary_emotion, intensity, valence, arousal, energia,
                sociabilidade, curiosidade, timestamp, duration, triggers,
                previous_emotion, transition_reason, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(uuid4()),
            state.primary_emotion.value,
            state.primary_intensity,
            valence,
            arousal,
            energia,
            sociabilidade,
            curiosidade,
            datetime.now().isoformat(),
            0,  # duration padrão
            json.dumps(triggers),
            previous_emotion,
            transition_reason,
            datetime.now().isoformat(),
            datetime.now().isoformat()
        ))
        
        self.db.connection.commit()
        cursor.close()
    
    async def _save_emotion_transition(
        self, 
        from_state: EmotionalState, 
        to_state: EmotionalState, 
        trigger: EmotionTriggerRequest
    ) -> None:
        """Salva transição emocional"""
        if not self.db.connection:
            await self.db.connect()
        
        cursor = self.db.connection.cursor()
        cursor.execute("""
            INSERT INTO emotion_transitions 
            (id, from_emotion, to_emotion, trigger_type, intensity_change, timestamp, context)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            str(uuid4()),
            from_state.primary_emotion.value,
            to_state.primary_emotion.value,
            trigger.trigger_event.value,
            to_state.primary_intensity - from_state.primary_intensity,
            datetime.now().isoformat(),
            json.dumps({
                "trigger_context": trigger.context,
                "from_intensity": from_state.primary_intensity,
                "to_intensity": to_state.primary_intensity
            })
        ))
        
        self.db.connection.commit()
        cursor.close()
    
    async def _load_current_state(self) -> Optional[EmotionalState]:
        """Carrega estado emocional atual da base de dados"""
        if not self.db.connection:
            await self.db.connect()
        
        cursor = self.db.connection.cursor()
        cursor.execute("""
            SELECT * FROM emotional_states 
            ORDER BY timestamp DESC 
            LIMIT 1
        """)
        
        row = cursor.fetchone()
        if not row:
            return None
        
        # Converter row para dict se necessário
        if hasattr(row, 'keys'):
            row_dict = dict(row)
        else:
            # Se row é uma tupla, precisamos dos nomes das colunas
            cursor.execute("PRAGMA table_info(emotional_states)")
            columns = [col[1] for col in cursor.fetchall()]
            row_dict = dict(zip(columns, row))
        
        cursor.close()
        return EmotionalState(
            primary_emotion=EmotionType(row_dict["primary_emotion"]),
            primary_intensity=row_dict.get("primary_intensity", row_dict.get("intensity", 0.5)),
            valence=row_dict.get("valence", 0.0),
            arousal=max(0.0, min(1.0, row_dict.get("arousal", 0.5))),
            dominance=max(0.0, min(1.0, row_dict.get("dominance", row_dict.get("energia", 0.5)))),
            secondary_emotions={},
            confidence=row_dict.get("confidence", 0.8),
            trigger=EmotionTrigger.SYSTEM_EVENT,
            context={"source": "database_load"}
        )


# Instância global do motor emocional
emotion_engine = EmotionEngine()