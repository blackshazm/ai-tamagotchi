"""
💭 THOUGHT SERVICE
Serviço de processamento de pensamentos para AI-Tamago
"""

import asyncio
import json
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from uuid import uuid4

from ..models.ai_tamago_schemas import (
    ThoughtType, ThoughtPriority, Thought, ThoughtRequest,
    EmotionType, EmotionalState
)
from ..core.database_schema import AITamagoDatabase


class ThoughtService:
    """Serviço de processamento de pensamentos do AI-Tamago"""
    
    def __init__(self, database: Optional[AITamagoDatabase] = None):
        self.db = database or AITamagoDatabase()
        self.active_thoughts: List[Thought] = []
        self.thought_patterns: Dict[str, Any] = {}
        self.generation_interval = 30  # segundos
        self.max_active_thoughts = 10
        self.last_generation = datetime.now()
    
    async def initialize(self) -> None:
        """Inicializa o serviço de pensamentos"""
        await self.db.connect()
        await self.db.create_tables()
        
        # Carregar pensamentos ativos
        await self._load_active_thoughts()
        
        # Carregar padrões de pensamento
        await self._load_thought_patterns()
    
    async def generate_thought(
        self, 
        context: Optional[Dict[str, Any]] = None,
        emotional_state: Optional[EmotionalState] = None
    ) -> Optional[Thought]:
        """Gera um novo pensamento baseado no contexto e estado emocional"""
        
        # Determinar tipo de pensamento
        thought_type = self._determine_thought_type(context, emotional_state)
        
        # Gerar conteúdo do pensamento
        content = await self._generate_thought_content(thought_type, context, emotional_state)
        
        if not content:
            return None
        
        # Calcular prioridade
        priority = self._calculate_priority(thought_type, emotional_state)
        
        # Criar pensamento
        thought = Thought(
            id=str(uuid4()),
            type=thought_type,
            content=content,
            priority=priority,
            emotional_context=emotional_state.primary_emotion if emotional_state else EmotionType.CURIOSITY,
            timestamp=datetime.now(),
            context=context or {},
            processed=False
        )
        
        # Salvar pensamento
        await self._save_thought(thought)
        
        # Adicionar aos pensamentos ativos
        self.active_thoughts.append(thought)
        
        # Limitar pensamentos ativos
        if len(self.active_thoughts) > self.max_active_thoughts:
            self.active_thoughts = self.active_thoughts[-self.max_active_thoughts:]
        
        return thought
    
    async def process_thought_request(self, request: ThoughtRequest) -> Thought:
        """Processa uma solicitação específica de pensamento"""
        
        # Gerar pensamento baseado na solicitação
        thought = Thought(
            id=str(uuid4()),
            type=request.type,
            content=request.content,
            priority=request.priority,
            emotional_context=request.emotional_context,
            timestamp=datetime.now(),
            context=request.context,
            processed=False
        )
        
        # Salvar pensamento
        await self._save_thought(thought)
        
        return thought
    
    async def get_active_thoughts(self) -> List[Thought]:
        """Retorna pensamentos ativos"""
        return self.active_thoughts.copy()
    
    async def get_thought_history(self, limit: int = 50) -> List[Thought]:
        """Retorna histórico de pensamentos"""
        
        if not self.db.connection:
            await self.db.connect()
        
        cursor = self.db.connection.cursor()
        cursor.execute("""
            SELECT * FROM thoughts 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        thoughts = []
        
        for row in rows:
            thought = Thought(
                id=row["id"],
                type=ThoughtType(row["type"]),
                content=row["content"],
                priority=ThoughtPriority(row["priority"]),
                emotional_context=EmotionType(row["emotional_context"]),
                timestamp=datetime.fromisoformat(row["timestamp"]),
                context=json.loads(row["context"]),
                processed=bool(row["processed"])
            )
            thoughts.append(thought)
        
        return thoughts
    
    async def get_thoughts_by_type(self, thought_type: ThoughtType, limit: int = 20) -> List[Thought]:
        """Retorna pensamentos por tipo"""
        
        if not self.db.connection:
            await self.db.connect()
        
        cursor = self.db.connection.cursor()
        cursor.execute("""
            SELECT * FROM thoughts 
            WHERE type = ?
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (thought_type.value, limit))
        
        rows = cursor.fetchall()
        thoughts = []
        
        for row in rows:
            thought = Thought(
                id=row["id"],
                type=ThoughtType(row["type"]),
                content=row["content"],
                priority=ThoughtPriority(row["priority"]),
                emotional_context=EmotionType(row["emotional_context"]),
                timestamp=datetime.fromisoformat(row["timestamp"]),
                context=json.loads(row["context"]),
                processed=bool(row["processed"])
            )
            thoughts.append(thought)
        
        return thoughts
    
    async def mark_thought_processed(self, thought_id: str) -> bool:
        """Marca um pensamento como processado"""
        
        if not self.db.connection:
            await self.db.connect()
        
        cursor = self.db.connection.cursor()
        cursor.execute("""
            UPDATE thoughts 
            SET processed = 1 
            WHERE id = ?
        """, (thought_id,))
        
        self.db.connection.commit()
        
        # Atualizar na lista ativa
        for thought in self.active_thoughts:
            if thought.id == thought_id:
                thought.processed = True
                break
        
        return cursor.rowcount > 0
    
    async def cleanup_old_thoughts(self, days: int = 30) -> int:
        """Remove pensamentos antigos"""
        
        if not self.db.connection:
            await self.db.connect()
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        cursor = self.db.connection.cursor()
        cursor.execute("""
            DELETE FROM thoughts 
            WHERE timestamp < ? AND processed = 1
        """, (cutoff_date.isoformat(),))
        
        self.db.connection.commit()
        
        return cursor.rowcount
    
    async def get_thought_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas dos pensamentos"""
        
        if not self.db.connection:
            await self.db.connect()
        
        cursor = self.db.connection.cursor()
        
        # Total de pensamentos
        cursor.execute("SELECT COUNT(*) FROM thoughts")
        total_thoughts = cursor.fetchone()[0]
        
        # Pensamentos por tipo
        cursor.execute("""
            SELECT type, COUNT(*) 
            FROM thoughts 
            GROUP BY type
        """)
        thoughts_by_type = dict(cursor.fetchall())
        
        # Pensamentos por prioridade
        cursor.execute("""
            SELECT priority, COUNT(*) 
            FROM thoughts 
            GROUP BY priority
        """)
        thoughts_by_priority = dict(cursor.fetchall())
        
        # Pensamentos processados vs não processados
        cursor.execute("""
            SELECT processed, COUNT(*) 
            FROM thoughts 
            GROUP BY processed
        """)
        processed_stats = dict(cursor.fetchall())
        
        # Pensamentos nas últimas 24h
        yesterday = datetime.now() - timedelta(days=1)
        cursor.execute("""
            SELECT COUNT(*) 
            FROM thoughts 
            WHERE timestamp > ?
        """, (yesterday.isoformat(),))
        recent_thoughts = cursor.fetchone()[0]
        
        return {
            "total_thoughts": total_thoughts,
            "thoughts_by_type": thoughts_by_type,
            "thoughts_by_priority": thoughts_by_priority,
            "processed_stats": processed_stats,
            "recent_thoughts": recent_thoughts,
            "active_thoughts": len(self.active_thoughts)
        }
    
    def _determine_thought_type(
        self, 
        context: Optional[Dict[str, Any]], 
        emotional_state: Optional[EmotionalState]
    ) -> ThoughtType:
        """Determina o tipo de pensamento baseado no contexto"""
        
        if not context:
            return ThoughtType.SPONTANEOUS
        
        # Mapeamento de contexto para tipos de pensamento
        if "memory" in context:
            return ThoughtType.MEMORY
        elif "reflection" in context:
            return ThoughtType.REFLECTION
        elif "planning" in context:
            return ThoughtType.PLANNING
        elif "creative" in context:
            return ThoughtType.CREATIVE
        elif "analytical" in context:
            return ThoughtType.ANALYTICAL
        elif "emotional" in context:
            return ThoughtType.EMOTIONAL
        else:
            return ThoughtType.SPONTANEOUS
    
    async def _generate_thought_content(
        self, 
        thought_type: ThoughtType, 
        context: Optional[Dict[str, Any]], 
        emotional_state: Optional[EmotionalState]
    ) -> Optional[str]:
        """Gera conteúdo do pensamento"""
        
        # Templates de pensamentos por tipo
        templates = {
            ThoughtType.SPONTANEOUS: [
                "Me pergunto sobre...",
                "Seria interessante se...",
                "Talvez eu devesse considerar...",
                "Que curioso como..."
            ],
            ThoughtType.MEMORY: [
                "Lembro-me de quando...",
                "Isso me faz pensar em...",
                "Já experienciei algo similar...",
                "Essa memória me traz..."
            ],
            ThoughtType.REFLECTION: [
                "Refletindo sobre isso...",
                "Analisando a situação...",
                "Considerando as implicações...",
                "Pensando mais profundamente..."
            ],
            ThoughtType.PLANNING: [
                "Preciso planejar...",
                "Seria bom organizar...",
                "Devo me preparar para...",
                "Vou estruturar..."
            ],
            ThoughtType.CREATIVE: [
                "E se eu tentasse...",
                "Uma ideia interessante seria...",
                "Poderia criar algo como...",
                "Imaginando possibilidades..."
            ],
            ThoughtType.ANALYTICAL: [
                "Analisando os dados...",
                "Considerando os fatores...",
                "Avaliando as opções...",
                "Processando informações..."
            ],
            ThoughtType.EMOTIONAL: [
                "Sinto que...",
                "Essa emoção me diz...",
                "Meu coração sugere...",
                "Emocionalmente, percebo..."
            ]
        }
        
        # Selecionar template aleatório
        thought_templates = templates.get(thought_type, templates[ThoughtType.SPONTANEOUS])
        base_content = random.choice(thought_templates)
        
        # Personalizar baseado no contexto e emoção
        if context:
            if "topic" in context:
                base_content += f" {context['topic']}"
            elif "subject" in context:
                base_content += f" {context['subject']}"
        
        if emotional_state:
            emotion_modifiers = {
                EmotionType.JOY: " com alegria",
                EmotionType.SADNESS: " com melancolia",
                EmotionType.CURIOSITY: " com curiosidade",
                EmotionType.EXCITEMENT: " com entusiasmo",
                EmotionType.CONTENTMENT: " com serenidade"
            }
            
            modifier = emotion_modifiers.get(emotional_state.primary_emotion, "")
            base_content += modifier
        
        return base_content
    
    def _calculate_priority(
        self, 
        thought_type: ThoughtType, 
        emotional_state: Optional[EmotionalState]
    ) -> ThoughtPriority:
        """Calcula prioridade do pensamento"""
        
        # Prioridades base por tipo
        type_priorities = {
            ThoughtType.EMOTIONAL: ThoughtPriority.HIGH,
            ThoughtType.PLANNING: ThoughtPriority.HIGH,
            ThoughtType.ANALYTICAL: ThoughtPriority.MEDIUM,
            ThoughtType.REFLECTION: ThoughtPriority.MEDIUM,
            ThoughtType.MEMORY: ThoughtPriority.LOW,
            ThoughtType.CREATIVE: ThoughtPriority.LOW,
            ThoughtType.SPONTANEOUS: ThoughtPriority.LOW
        }
        
        base_priority = type_priorities.get(thought_type, ThoughtPriority.LOW)
        
        # Ajustar baseado no estado emocional
        if emotional_state and emotional_state.intensity > 0.7:
            # Emoções intensas aumentam prioridade
            if base_priority == ThoughtPriority.LOW:
                return ThoughtPriority.MEDIUM
            elif base_priority == ThoughtPriority.MEDIUM:
                return ThoughtPriority.HIGH
        
        return base_priority
    
    async def _save_thought(self, thought: Thought) -> None:
        """Salva pensamento na base de dados"""
        if not self.db.connection:
            await self.db.connect()
        
        cursor = self.db.connection.cursor()
        cursor.execute("""
            INSERT INTO thoughts 
            (id, type, content, priority, emotional_context, timestamp, context, processed)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            thought.id,
            thought.type.value,
            thought.content,
            thought.priority.value,
            thought.emotional_context.value,
            thought.timestamp.isoformat(),
            json.dumps(thought.context),
            thought.processed
        ))
        
        self.db.connection.commit()
    
    async def _load_active_thoughts(self) -> None:
        """Carrega pensamentos ativos da base de dados"""
        if not self.db.connection:
            await self.db.connect()
        
        # Carregar pensamentos não processados das últimas 24h
        yesterday = datetime.now() - timedelta(days=1)
        
        cursor = self.db.connection.cursor()
        cursor.execute("""
            SELECT * FROM thoughts 
            WHERE processed = 0 AND timestamp > ?
            ORDER BY priority DESC, timestamp DESC
            LIMIT ?
        """, (yesterday.isoformat(), self.max_active_thoughts))
        
        rows = cursor.fetchall()
        self.active_thoughts = []
        
        for row in rows:
            thought = Thought(
                id=row["id"],
                type=ThoughtType(row["type"]),
                content=row["content"],
                priority=ThoughtPriority(row["priority"]),
                emotional_context=EmotionType(row["emotional_context"]),
                timestamp=datetime.fromisoformat(row["timestamp"]),
                context=json.loads(row["context"]),
                processed=bool(row["processed"])
            )
            self.active_thoughts.append(thought)
    
    async def _load_thought_patterns(self) -> None:
        """Carrega padrões de pensamento"""
        # Por enquanto, padrões simples
        self.thought_patterns = {
            "generation_frequency": {
                EmotionType.EXCITEMENT: 0.8,
                EmotionType.CURIOSITY: 0.7,
                EmotionType.CONTENTMENT: 0.3,
                EmotionType.SADNESS: 0.4
            },
            "type_preferences": {
                EmotionType.JOY: [ThoughtType.CREATIVE, ThoughtType.SPONTANEOUS],
                EmotionType.SADNESS: [ThoughtType.REFLECTION, ThoughtType.MEMORY],
                EmotionType.CURIOSITY: [ThoughtType.ANALYTICAL, ThoughtType.SPONTANEOUS],
                EmotionType.EXCITEMENT: [ThoughtType.PLANNING, ThoughtType.CREATIVE]
            }
        }


# Instância global do serviço de pensamentos
thought_service = ThoughtService()