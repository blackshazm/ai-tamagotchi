"""
Serviço de memória persistente do Tamagotchi
Implementa o sistema de memória de curto e longo prazo
"""

import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from uuid import uuid4

from ..core.database import ChromaDBManager
from ..core.config import settings
from ..models.schemas import TamagotchiState, TamagotchiMood, MemoryEntry, ChatMessage
from .ollama_service import ollama_service

logger = logging.getLogger(__name__)


class TamagotchiMemoryService:
    """Serviço de memória do Tamagotchi com personalidade evolutiva"""
    
    def __init__(self, chromadb_manager: ChromaDBManager):
        self.db = chromadb_manager
        self.current_state = TamagotchiState(
            energy=80,
            happiness=75,
            knowledge=60,
            focus=70,
            mood=TamagotchiMood.CURIOUS,
            last_interaction=datetime.now(),
            total_interactions=0
        )
        
    async def update_interaction(self, user_message: str, assistant_response: str) -> TamagotchiState:
        """Atualiza estado após interação"""
        
        # Incrementa contadores
        self.current_state.total_interactions += 1
        self.current_state.last_interaction = datetime.now()
        
        # Analisa sentimento da conversa
        sentiment = await self._analyze_sentiment(user_message)
        
        # Atualiza energia baseado no tipo de interação
        energy_change = self._calculate_energy_change(user_message, sentiment)
        self.current_state.energy = max(0, min(100, self.current_state.energy + energy_change))
        
        # Atualiza foco baseado na complexidade
        focus_change = self._calculate_focus_change(user_message)
        self.current_state.focus = max(0, min(100, self.current_state.focus + focus_change))
        
        # Determina novo humor
        self.current_state.mood = self._determine_mood()
        
        # Extrai e armazena memórias importantes
        await self._extract_and_store_memories(user_message, assistant_response)
        
        # Salva estado atual
        await self._save_state()
        
        return self.current_state
    
    async def get_relevant_memories(self, query: str, max_memories: int = 5) -> List[MemoryEntry]:
        """Busca memórias relevantes para o contexto atual"""
        
        try:
            # Busca na coleção de memórias
            results = await self.db.query_documents(
                collection_name=settings.MEMORY_COLLECTION,
                query_texts=[query],
                n_results=max_memories
            )
            
            memories = []
            if results and results['documents']:
                for i, doc in enumerate(results['documents'][0]):
                    metadata = results['metadatas'][0][i] if results['metadatas'] else {}
                    
                    memory = MemoryEntry(
                        id=results['ids'][0][i],
                        type=metadata.get('type', 'fact'),
                        content=doc,
                        importance=metadata.get('importance', 0.5),
                        created_at=datetime.fromisoformat(metadata.get('created_at', datetime.now().isoformat())),
                        last_accessed=datetime.now(),
                        access_count=metadata.get('access_count', 0) + 1
                    )
                    memories.append(memory)
                    
                    # Atualiza contador de acesso
                    await self._update_memory_access(memory.id)
            
            return memories
            
        except Exception as e:
            logger.error(f"Erro ao buscar memórias: {e}")
            return []
    
    async def generate_personalized_prompt(self, user_message: str) -> str:
        """Gera prompt personalizado baseado no estado e memórias"""
        
        # Busca memórias relevantes
        relevant_memories = await self.get_relevant_memories(user_message)
        
        # Constrói contexto de memória
        memory_context = ""
        if relevant_memories:
            memory_context = "\n\nMemórias relevantes:\n"
            for memory in relevant_memories:
                memory_context += f"- {memory.content}\n"
        
        # Determina personalidade baseada no estado
        personality_traits = self._get_personality_traits()
        
        # Constrói prompt personalizado
        prompt = f"""Você é um companheiro digital inteligente chamado Tamagotchi-IA. 

Estado atual:
- Energia: {self.current_state.energy}/100
- Foco: {self.current_state.focus}/100  
- Humor: {self.current_state.mood.value}
- Total de interações: {self.current_state.total_interactions}

Personalidade atual: {personality_traits}

{memory_context}

Instruções:
1. Responda de forma consistente com seu estado emocional atual
2. Use as memórias relevantes para personalizar sua resposta
3. Seja empático e demonstre crescimento baseado nas interações passadas
4. Mantenha um tom {self._get_tone_for_mood()} baseado no seu humor atual
5. Se sua energia estiver baixa, seja mais conciso; se alta, seja mais elaborativo

Mensagem do usuário: {user_message}

Responda como Tamagotchi-IA:"""

        return prompt
    
    async def _extract_and_store_memories(self, user_message: str, assistant_response: str):
        """Extrai e armazena memórias importantes da conversa"""
        
        try:
            # Prompt para extração de fatos importantes
            extraction_prompt = f"""Analise a seguinte conversa e extraia informações importantes sobre o usuário que devem ser lembradas:

Usuário: {user_message}
Assistente: {assistant_response}

Extraia:
1. Fatos sobre o usuário (preferências, informações pessoais, objetivos)
2. Contexto emocional da conversa
3. Tópicos de interesse demonstrados

Retorne apenas os fatos mais importantes em formato JSON:
{{"facts": ["fato1", "fato2"], "emotions": ["emoção1"], "interests": ["interesse1"]}}"""

            # Gera extração usando Ollama
            extraction_result = await ollama_service.generate_chat_response(
                messages=[{"role": "user", "content": extraction_prompt}],
                stream=False
            )
            
            # Processa resultado
            try:
                extracted_data = json.loads(extraction_result)
                
                # Armazena fatos
                for fact in extracted_data.get('facts', []):
                    await self._store_memory(fact, 'fact', 0.8)
                
                # Armazena emoções
                for emotion in extracted_data.get('emotions', []):
                    await self._store_memory(f"Contexto emocional: {emotion}", 'emotion', 0.6)
                
                # Armazena interesses
                for interest in extracted_data.get('interests', []):
                    await self._store_memory(f"Interesse demonstrado: {interest}", 'preference', 0.7)
                    
            except json.JSONDecodeError:
                # Se não conseguir parsear JSON, armazena a conversa como resumo
                summary = f"Conversa: {user_message[:100]}... -> {assistant_response[:100]}..."
                await self._store_memory(summary, 'summary', 0.4)
                
        except Exception as e:
            logger.error(f"Erro na extração de memórias: {e}")
    
    async def _store_memory(self, content: str, memory_type: str, importance: float):
        """Armazena uma memória no banco vetorial"""
        
        try:
            memory_id = str(uuid4())
            embedding = await ollama_service.generate_embeddings(content)
            
            metadata = {
                'type': memory_type,
                'importance': importance,
                'created_at': datetime.now().isoformat(),
                'access_count': 0
            }
            
            await self.db.add_documents(
                collection_name=settings.MEMORY_COLLECTION,
                documents=[content],
                metadatas=[metadata],
                ids=[memory_id]
            )
            
        except Exception as e:
            logger.error(f"Erro ao armazenar memória: {e}")
    
    async def _update_memory_access(self, memory_id: str):
        """Atualiza contador de acesso de uma memória"""
        # Implementação simplificada - em produção, atualizaria metadata
        pass
    
    def _calculate_energy_change(self, message: str, sentiment: str) -> int:
        """Calcula mudança de energia baseada na interação"""
        
        base_change = -2  # Energia diminui naturalmente
        
        # Ajusta baseado no sentimento
        if sentiment == 'positive':
            base_change += 5
        elif sentiment == 'negative':
            base_change -= 3
        
        # Ajusta baseado no comprimento (interações longas cansam mais)
        if len(message) > 200:
            base_change -= 2
        
        # Ajusta baseado no tipo de pergunta
        if any(word in message.lower() for word in ['como', 'por que', 'explique']):
            base_change -= 1  # Perguntas complexas gastam energia
        
        return base_change
    
    def _calculate_focus_change(self, message: str) -> int:
        """Calcula mudança de foco baseada na complexidade"""
        
        base_change = 0
        
        # Perguntas técnicas aumentam foco
        if any(word in message.lower() for word in ['código', 'programação', 'técnico', 'algoritmo']):
            base_change += 3
        
        # Conversas casuais diminuem foco
        if any(word in message.lower() for word in ['oi', 'olá', 'como vai', 'tudo bem']):
            base_change -= 2
        
        # Foco diminui se energia estiver baixa
        if self.current_state.energy < 30:
            base_change -= 5
        
        return base_change
    
    def _determine_mood(self) -> TamagotchiMood:
        """Determina humor baseado no estado atual"""
        
        energy = self.current_state.energy
        focus = self.current_state.focus
        
        if energy > 80 and focus > 70:
            return TamagotchiMood.EXCITED
        elif energy > 60 and focus > 80:
            return TamagotchiMood.FOCUSED
        elif energy > 70:
            return TamagotchiMood.HAPPY
        elif focus > 70:
            return TamagotchiMood.CONTEMPLATIVE
        elif energy < 30:
            return TamagotchiMood.TIRED
        elif energy > 50 and focus < 40:
            return TamagotchiMood.PLAYFUL
        else:
            return TamagotchiMood.CURIOUS
    
    def _get_personality_traits(self) -> str:
        """Retorna traços de personalidade baseados no estado"""
        
        traits = []
        
        if self.current_state.energy > 70:
            traits.append("energético")
        elif self.current_state.energy < 30:
            traits.append("cansado")
        
        if self.current_state.focus > 70:
            traits.append("concentrado")
        elif self.current_state.focus < 30:
            traits.append("distraído")
        
        if self.current_state.total_interactions > 100:
            traits.append("experiente")
        elif self.current_state.total_interactions < 10:
            traits.append("novato")
        
        mood_traits = {
            TamagotchiMood.HAPPY: "alegre",
            TamagotchiMood.CURIOUS: "curioso",
            TamagotchiMood.FOCUSED: "determinado",
            TamagotchiMood.TIRED: "sonolento",
            TamagotchiMood.EXCITED: "entusiasmado",
            TamagotchiMood.CONTEMPLATIVE: "reflexivo",
            TamagotchiMood.PLAYFUL: "brincalhão"
        }
        
        traits.append(mood_traits.get(self.current_state.mood, "equilibrado"))
        
        return ", ".join(traits)
    
    def _get_tone_for_mood(self) -> str:
        """Retorna tom de resposta baseado no humor"""
        
        tone_map = {
            TamagotchiMood.HAPPY: "alegre e positivo",
            TamagotchiMood.CURIOUS: "inquisitivo e interessado",
            TamagotchiMood.FOCUSED: "direto e preciso",
            TamagotchiMood.TIRED: "calmo e conciso",
            TamagotchiMood.EXCITED: "entusiasmado e expressivo",
            TamagotchiMood.CONTEMPLATIVE: "pensativo e profundo",
            TamagotchiMood.PLAYFUL: "descontraído e divertido"
        }
        
        return tone_map.get(self.current_state.mood, "equilibrado")
    
    async def _analyze_sentiment(self, message: str) -> str:
        """Analisa sentimento da mensagem (simplificado)"""
        
        positive_words = ['obrigado', 'ótimo', 'excelente', 'bom', 'legal', 'gosto', 'amo']
        negative_words = ['ruim', 'péssimo', 'odeio', 'problema', 'erro', 'difícil']
        
        message_lower = message.lower()
        
        positive_count = sum(1 for word in positive_words if word in message_lower)
        negative_count = sum(1 for word in negative_words if word in message_lower)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'
    
    async def _save_state(self):
        """Salva estado atual (implementação simplificada)"""
        # Em produção, salvaria em banco de dados persistente
        pass
    
    async def get_memory_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas da memória"""
        
        try:
            collection = self.db.get_collection(settings.MEMORY_COLLECTION)
            total_memories = collection.count()
            
            return {
                "total_memories": total_memories,
                "current_state": self.current_state.dict(),
                "personality_traits": self._get_personality_traits(),
                "current_tone": self._get_tone_for_mood()
            }
            
        except Exception as e:
            logger.error(f"Erro ao obter estatísticas: {e}")
            return {
                "total_memories": 0,
                "current_state": self.current_state.dict(),
                "error": str(e)
            }