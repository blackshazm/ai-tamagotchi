"""
Serviço de Memória Emocional para AI-Tamago
Gerencia memórias com contexto emocional e recuperação baseada em estado emocional
"""

import asyncio
import json
import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from uuid import uuid4

from ..models.ai_tamago_schemas import (
    EmotionalMemory, 
    MemoryType, 
    EmotionType,
    EmotionalState
)


class EmotionalMemoryService:
    """Serviço de memória emocional do AI-Tamago"""
    
    def __init__(self, database: Optional[str] = None):
        self.db_path = database or "data/ai_tamago.db"
        self._connection = None
    
    async def connect(self) -> None:
        """Conecta à base de dados"""
        if not self._connection:
            self._connection = sqlite3.connect(self.db_path)
            self._connection.row_factory = sqlite3.Row
    
    async def disconnect(self) -> None:
        """Desconecta da base de dados"""
        if self._connection:
            self._connection.close()
            self._connection = None
    
    async def store_memory(
        self, 
        content: str,
        memory_type: MemoryType,
        emotional_context: EmotionalState,
        importance: float = 0.5,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """Armazena uma nova memória emocional"""
        
        memory_id = str(uuid4())
        timestamp = datetime.now()
        
        # Calcular valência emocional
        emotional_valence = self._calculate_emotional_valence(emotional_context)
        
        # Preparar dados
        memory_data = {
            "id": memory_id,
            "content": content,
            "memory_type": memory_type.value,
            "emotional_context": json.dumps(emotional_context.dict()),
            "emotional_valence": emotional_valence,
            "importance": importance,
            "created_at": timestamp.isoformat(),
            "last_accessed": timestamp.isoformat(),
            "access_count": 0,
            "metadata": json.dumps(metadata or {})
        }
        
        # Inserir na base de dados
        await self.connect()
        cursor = self._connection.cursor()
        
        cursor.execute("""
            INSERT INTO emotional_memories 
            (id, content, memory_type, emotional_context, emotional_valence, 
             importance, created_at, last_accessed, access_count, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            memory_data["id"], memory_data["content"], memory_data["memory_type"],
            memory_data["emotional_context"], memory_data["emotional_valence"],
            memory_data["importance"], memory_data["created_at"], 
            memory_data["last_accessed"], memory_data["access_count"],
            memory_data["metadata"]
        ))
        
        self._connection.commit()
        
        return memory_id
    
    async def retrieve_memories(
        self,
        query: Optional[str] = None,
        emotion_filter: Optional[EmotionType] = None,
        memory_type_filter: Optional[MemoryType] = None,
        limit: int = 10,
        min_importance: float = 0.0
    ) -> List[EmotionalMemory]:
        """Recupera memórias baseado em critérios"""
        
        await self.connect()
        cursor = self._connection.cursor()
        
        # Construir query SQL
        sql_conditions = ["importance >= ?"]
        params = [min_importance]
        
        if memory_type_filter:
            sql_conditions.append("memory_type = ?")
            params.append(memory_type_filter.value)
        
        if emotion_filter:
            sql_conditions.append("emotional_context LIKE ?")
            params.append(f"%{emotion_filter.value}%")
        
        if query:
            sql_conditions.append("content LIKE ?")
            params.append(f"%{query}%")
        
        sql = f"""
            SELECT * FROM emotional_memories 
            WHERE {' AND '.join(sql_conditions)}
            ORDER BY importance DESC, created_at DESC
            LIMIT ?
        """
        params.append(limit)
        
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        
        # Converter para objetos EmotionalMemory
        memories = []
        for row in rows:
            # Atualizar contador de acesso
            await self._update_access_count(row["id"])
            
            memory = EmotionalMemory(
                id=row["id"],
                content=row["content"],
                memory_type=MemoryType(row["memory_type"]),
                emotional_context=json.loads(row["emotional_context"]),
                emotional_valence=row["emotional_valence"],
                importance=row["importance"],
                created_at=datetime.fromisoformat(row["created_at"]),
                last_accessed=datetime.fromisoformat(row["last_accessed"]),
                access_count=row["access_count"],
                metadata=json.loads(row["metadata"])
            )
            memories.append(memory)
        
        return memories
    
    async def get_memory_by_id(self, memory_id: str) -> Optional[EmotionalMemory]:
        """Recupera uma memória específica por ID"""
        
        await self.connect()
        cursor = self._connection.cursor()
        
        cursor.execute("SELECT * FROM emotional_memories WHERE id = ?", (memory_id,))
        row = cursor.fetchone()
        
        if not row:
            return None
        
        # Atualizar contador de acesso
        await self._update_access_count(memory_id)
        
        return EmotionalMemory(
            id=row["id"],
            content=row["content"],
            memory_type=MemoryType(row["memory_type"]),
            emotional_context=json.loads(row["emotional_context"]),
            emotional_valence=row["emotional_valence"],
            importance=row["importance"],
            created_at=datetime.fromisoformat(row["created_at"]),
            last_accessed=datetime.fromisoformat(row["last_accessed"]),
            access_count=row["access_count"],
            metadata=json.loads(row["metadata"])
        )
    
    async def update_memory_importance(self, memory_id: str, new_importance: float) -> bool:
        """Atualiza a importância de uma memória"""
        
        await self.connect()
        cursor = self._connection.cursor()
        
        cursor.execute(
            "UPDATE emotional_memories SET importance = ? WHERE id = ?",
            (new_importance, memory_id)
        )
        
        self._connection.commit()
        return cursor.rowcount > 0
    
    async def delete_memory(self, memory_id: str) -> bool:
        """Remove uma memória"""
        
        await self.connect()
        cursor = self._connection.cursor()
        
        cursor.execute("DELETE FROM emotional_memories WHERE id = ?", (memory_id,))
        self._connection.commit()
        
        return cursor.rowcount > 0
    
    async def get_memory_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas das memórias"""
        
        await self.connect()
        cursor = self._connection.cursor()
        
        # Contagem total
        cursor.execute("SELECT COUNT(*) as total FROM emotional_memories")
        total = cursor.fetchone()["total"]
        
        # Por tipo
        cursor.execute("""
            SELECT memory_type, COUNT(*) as count 
            FROM emotional_memories 
            GROUP BY memory_type
        """)
        by_type = {row["memory_type"]: row["count"] for row in cursor.fetchall()}
        
        # Por valência emocional
        cursor.execute("""
            SELECT 
                AVG(emotional_valence) as avg_valence,
                MIN(emotional_valence) as min_valence,
                MAX(emotional_valence) as max_valence
            FROM emotional_memories
        """)
        valence_stats = cursor.fetchone()
        
        # Memórias mais acessadas
        cursor.execute("""
            SELECT id, content, access_count 
            FROM emotional_memories 
            ORDER BY access_count DESC 
            LIMIT 5
        """)
        most_accessed = [
            {"id": row["id"], "content": row["content"][:100], "access_count": row["access_count"]}
            for row in cursor.fetchall()
        ]
        
        return {
            "total_memories": total,
            "by_type": by_type,
            "emotional_valence": {
                "average": valence_stats["avg_valence"] or 0,
                "min": valence_stats["min_valence"] or 0,
                "max": valence_stats["max_valence"] or 0
            },
            "most_accessed": most_accessed
        }
    
    async def cleanup_old_memories(self, days_threshold: int = 30) -> int:
        """Remove memórias antigas com baixa importância"""
        
        cutoff_date = datetime.now() - timedelta(days=days_threshold)
        
        await self.connect()
        cursor = self._connection.cursor()
        
        cursor.execute("""
            DELETE FROM emotional_memories 
            WHERE created_at < ? AND importance < 0.3 AND access_count < 2
        """, (cutoff_date.isoformat(),))
        
        self._connection.commit()
        return cursor.rowcount
    
    async def _update_access_count(self, memory_id: str) -> None:
        """Atualiza contador de acesso de uma memória"""
        
        cursor = self._connection.cursor()
        cursor.execute("""
            UPDATE emotional_memories 
            SET access_count = access_count + 1, last_accessed = ?
            WHERE id = ?
        """, (datetime.now().isoformat(), memory_id))
        
        self._connection.commit()
    
    def _calculate_emotional_valence(self, emotional_state: EmotionalState) -> float:
        """Calcula valência emocional (-1 a 1)"""
        
        # Mapeamento de emoções para valência
        emotion_valences = {
            EmotionType.JOY: 0.8,
            EmotionType.SADNESS: -0.7,
            EmotionType.ANGER: -0.6,
            EmotionType.FEAR: -0.5,
            EmotionType.SURPRISE: 0.3,
            EmotionType.DISGUST: -0.4,
            EmotionType.ANTICIPATION: 0.4,
            EmotionType.TRUST: 0.6,
            EmotionType.CURIOSITY: 0.5,
            EmotionType.CONFUSION: -0.2,
            EmotionType.EXCITEMENT: 0.7,
            EmotionType.BOREDOM: -0.3,
            EmotionType.CONTENTMENT: 0.6,
            EmotionType.FRUSTRATION: -0.5,
            EmotionType.PRIDE: 0.7,
            EmotionType.SHAME: -0.6,
            EmotionType.GRATITUDE: 0.8,
            EmotionType.ENVY: -0.4,
            EmotionType.HOPE: 0.6,
            EmotionType.DESPAIR: -0.8
        }
        
        base_valence = emotion_valences.get(emotional_state.primary_emotion, 0.0)
        
        # Ajustar pela intensidade
        adjusted_valence = base_valence * emotional_state.intensity
        
        # Garantir que está no range [-1, 1]
        return max(-1.0, min(1.0, adjusted_valence))


# Instância global do serviço
emotional_memory_service = EmotionalMemoryService()