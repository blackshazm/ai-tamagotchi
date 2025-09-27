"""
🎭 PERSONALITY SERVICE
Serviço de gestão de personalidade para AI-Tamago
"""

import json
import math
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from uuid import uuid4

from ..models.ai_tamago_schemas import (
    PersonalityTrait, PersonalityProfile, PersonalityUpdate,
    EmotionalState, EmotionType
)
from ..core.database_schema import AITamagoDatabase


class PersonalityService:
    """Serviço de gestão de personalidade do AI-Tamago"""
    
    def __init__(self, database: Optional[AITamagoDatabase] = None):
        self.db = database or AITamagoDatabase()
        self.current_profile: Optional[PersonalityProfile] = None
        self.trait_evolution_rate = 0.01  # Taxa de evolução dos traços
        self.max_trait_change = 0.1  # Mudança máxima por atualização
        self.personality_history: List[PersonalityProfile] = []
    
    async def initialize(self) -> None:
        """Inicializa o serviço de personalidade"""
        await self.db.connect()
        await self.db.create_tables()
        
        # Carregar perfil atual
        self.current_profile = await self._load_current_profile()
        
        if not self.current_profile:
            # Criar perfil inicial
            self.current_profile = await self._create_initial_profile()
            await self._save_personality_profile(self.current_profile)
    
    async def get_current_profile(self) -> PersonalityProfile:
        """Retorna o perfil de personalidade atual"""
        if not self.current_profile:
            await self.initialize()
        
        return self.current_profile
    
    async def update_personality(
        self, 
        emotional_state: EmotionalState,
        interaction_context: Optional[Dict[str, Any]] = None
    ) -> PersonalityProfile:
        """Atualiza a personalidade baseada no estado emocional e contexto"""
        
        if not self.current_profile:
            await self.initialize()
        
        # Calcular mudanças nos traços
        trait_changes = self._calculate_trait_changes(emotional_state, interaction_context)
        
        # Aplicar mudanças
        new_traits = {}
        for trait, current_value in self.current_profile.traits.items():
            change = trait_changes.get(trait, 0.0)
            new_value = self._apply_trait_change(current_value, change)
            new_traits[trait] = new_value
        
        # Criar novo perfil
        new_profile = PersonalityProfile(
            traits=new_traits,
            dominant_traits=self._identify_dominant_traits(new_traits),
            personality_type=self._determine_personality_type(new_traits),
            last_updated=datetime.now(),
            evolution_history=self.current_profile.evolution_history + [
                {
                    "timestamp": datetime.now().isoformat(),
                    "changes": trait_changes,
                    "trigger": {
                        "emotion": emotional_state.primary_emotion.value,
                        "intensity": emotional_state.intensity,
                        "context": interaction_context or {}
                    }
                }
            ]
        )
        
        # Salvar novo perfil
        await self._save_personality_profile(new_profile)
        
        # Atualizar perfil atual
        old_profile = self.current_profile
        self.current_profile = new_profile
        
        # Adicionar ao histórico
        self.personality_history.append(old_profile)
        
        # Limitar histórico
        if len(self.personality_history) > 50:
            self.personality_history = self.personality_history[-50:]
        
        return new_profile
    
    async def get_personality_evolution(self, days: int = 30) -> List[Dict[str, Any]]:
        """Retorna evolução da personalidade nos últimos dias"""
        
        if not self.db.connection:
            await self.db.connect()
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        cursor = self.db.connection.cursor()
        cursor.execute("""
            SELECT * FROM personality_profiles 
            WHERE last_updated > ?
            ORDER BY last_updated ASC
        """, (cutoff_date.isoformat(),))
        
        rows = cursor.fetchall()
        evolution = []
        
        for row in rows:
            profile_data = {
                "timestamp": datetime.fromisoformat(row["last_updated"]),
                "traits": json.loads(row["traits"]),
                "dominant_traits": json.loads(row["dominant_traits"]),
                "personality_type": row["personality_type"]
            }
            evolution.append(profile_data)
        
        return evolution
    
    async def get_trait_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas dos traços de personalidade"""
        
        if not self.current_profile:
            await self.initialize()
        
        # Estatísticas básicas
        traits = self.current_profile.traits
        
        stats = {
            "current_traits": traits,
            "dominant_traits": self.current_profile.dominant_traits,
            "personality_type": self.current_profile.personality_type,
            "trait_averages": {
                "openness": traits.get(PersonalityTrait.OPENNESS, 0.5),
                "conscientiousness": traits.get(PersonalityTrait.CONSCIENTIOUSNESS, 0.5),
                "extraversion": traits.get(PersonalityTrait.EXTRAVERSION, 0.5),
                "agreeableness": traits.get(PersonalityTrait.AGREEABLENESS, 0.5),
                "neuroticism": traits.get(PersonalityTrait.NEUROTICISM, 0.5)
            },
            "trait_balance": self._calculate_trait_balance(traits),
            "evolution_count": len(self.current_profile.evolution_history),
            "last_updated": self.current_profile.last_updated
        }
        
        return stats
    
    async def predict_personality_response(
        self, 
        scenario: str, 
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Prediz como a personalidade reagiria a um cenário"""
        
        if not self.current_profile:
            await self.initialize()
        
        traits = self.current_profile.traits
        
        # Analisar cenário e prever resposta baseada nos traços
        response_factors = {
            "emotional_response": self._predict_emotional_response(scenario, traits),
            "behavioral_tendency": self._predict_behavioral_tendency(scenario, traits),
            "decision_style": self._predict_decision_style(scenario, traits),
            "social_approach": self._predict_social_approach(scenario, traits),
            "stress_response": self._predict_stress_response(scenario, traits)
        }
        
        # Calcular confiança da predição
        confidence = self._calculate_prediction_confidence(traits)
        
        return {
            "scenario": scenario,
            "predicted_response": response_factors,
            "confidence": confidence,
            "dominant_influences": self.current_profile.dominant_traits,
            "personality_type": self.current_profile.personality_type
        }
    
    def _calculate_trait_changes(
        self, 
        emotional_state: EmotionalState,
        context: Optional[Dict[str, Any]]
    ) -> Dict[PersonalityTrait, float]:
        """Calcula mudanças nos traços baseadas no estado emocional"""
        
        changes = {}
        
        # Mapeamento de emoções para mudanças de traços
        emotion_trait_influences = {
            EmotionType.JOY: {
                PersonalityTrait.EXTRAVERSION: 0.02,
                PersonalityTrait.AGREEABLENESS: 0.01,
                PersonalityTrait.NEUROTICISM: -0.01
            },
            EmotionType.SADNESS: {
                PersonalityTrait.NEUROTICISM: 0.02,
                PersonalityTrait.EXTRAVERSION: -0.01,
                PersonalityTrait.OPENNESS: -0.005
            },
            EmotionType.ANGER: {
                PersonalityTrait.NEUROTICISM: 0.015,
                PersonalityTrait.AGREEABLENESS: -0.02,
                PersonalityTrait.CONSCIENTIOUSNESS: -0.01
            },
            EmotionType.FEAR: {
                PersonalityTrait.NEUROTICISM: 0.025,
                PersonalityTrait.OPENNESS: -0.015,
                PersonalityTrait.EXTRAVERSION: -0.02
            },
            EmotionType.CURIOSITY: {
                PersonalityTrait.OPENNESS: 0.03,
                PersonalityTrait.CONSCIENTIOUSNESS: 0.01
            },
            EmotionType.EXCITEMENT: {
                PersonalityTrait.EXTRAVERSION: 0.025,
                PersonalityTrait.OPENNESS: 0.015,
                PersonalityTrait.NEUROTICISM: -0.005
            },
            EmotionType.CONTENTMENT: {
                PersonalityTrait.AGREEABLENESS: 0.015,
                PersonalityTrait.NEUROTICISM: -0.02,
                PersonalityTrait.CONSCIENTIOUSNESS: 0.01
            }
        }
        
        # Aplicar influências emocionais
        emotion_influences = emotion_trait_influences.get(emotional_state.primary_emotion, {})
        
        for trait, influence in emotion_influences.items():
            # Ajustar pela intensidade emocional
            adjusted_influence = influence * emotional_state.intensity * self.trait_evolution_rate
            changes[trait] = adjusted_influence
        
        # Aplicar influências do contexto
        if context:
            context_influences = self._calculate_context_influences(context)
            for trait, influence in context_influences.items():
                changes[trait] = changes.get(trait, 0.0) + influence
        
        return changes
    
    def _calculate_context_influences(self, context: Dict[str, Any]) -> Dict[PersonalityTrait, float]:
        """Calcula influências do contexto nos traços"""
        
        influences = {}
        
        # Contextos sociais
        if context.get("social_interaction"):
            influences[PersonalityTrait.EXTRAVERSION] = 0.01
            influences[PersonalityTrait.AGREEABLENESS] = 0.005
        
        # Contextos de aprendizado
        if context.get("learning") or context.get("new_information"):
            influences[PersonalityTrait.OPENNESS] = 0.015
            influences[PersonalityTrait.CONSCIENTIOUSNESS] = 0.01
        
        # Contextos de stress
        if context.get("stress") or context.get("pressure"):
            influences[PersonalityTrait.NEUROTICISM] = 0.02
            influences[PersonalityTrait.CONSCIENTIOUSNESS] = -0.005
        
        # Contextos criativos
        if context.get("creative") or context.get("artistic"):
            influences[PersonalityTrait.OPENNESS] = 0.02
            influences[PersonalityTrait.EXTRAVERSION] = 0.01
        
        # Contextos de cooperação
        if context.get("cooperation") or context.get("teamwork"):
            influences[PersonalityTrait.AGREEABLENESS] = 0.015
            influences[PersonalityTrait.CONSCIENTIOUSNESS] = 0.01
        
        return influences
    
    def _apply_trait_change(self, current_value: float, change: float) -> float:
        """Aplica mudança a um traço com limites"""
        
        # Limitar mudança máxima
        change = max(-self.max_trait_change, min(self.max_trait_change, change))
        
        # Aplicar mudança
        new_value = current_value + change
        
        # Garantir que está no range [0, 1]
        return max(0.0, min(1.0, new_value))
    
    def _identify_dominant_traits(self, traits: Dict[PersonalityTrait, float]) -> List[PersonalityTrait]:
        """Identifica traços dominantes (acima de 0.7)"""
        
        dominant = []
        for trait, value in traits.items():
            if value > 0.7:
                dominant.append(trait)
        
        # Se nenhum traço é dominante, pegar os 2 maiores
        if not dominant:
            sorted_traits = sorted(traits.items(), key=lambda x: x[1], reverse=True)
            dominant = [trait for trait, _ in sorted_traits[:2]]
        
        return dominant
    
    def _determine_personality_type(self, traits: Dict[PersonalityTrait, float]) -> str:
        """Determina tipo de personalidade baseado nos traços"""
        
        # Sistema simplificado baseado nos Big Five
        openness = traits.get(PersonalityTrait.OPENNESS, 0.5)
        conscientiousness = traits.get(PersonalityTrait.CONSCIENTIOUSNESS, 0.5)
        extraversion = traits.get(PersonalityTrait.EXTRAVERSION, 0.5)
        agreeableness = traits.get(PersonalityTrait.AGREEABLENESS, 0.5)
        neuroticism = traits.get(PersonalityTrait.NEUROTICISM, 0.5)
        
        # Determinar tipo baseado em combinações
        if extraversion > 0.6 and agreeableness > 0.6:
            return "Social e Cooperativo"
        elif openness > 0.7 and conscientiousness > 0.6:
            return "Criativo e Organizado"
        elif conscientiousness > 0.7 and neuroticism < 0.4:
            return "Disciplinado e Estável"
        elif openness > 0.7 and extraversion > 0.6:
            return "Aventureiro e Expressivo"
        elif agreeableness > 0.7 and neuroticism < 0.4:
            return "Empático e Calmo"
        elif conscientiousness > 0.6 and agreeableness > 0.6:
            return "Confiável e Amigável"
        elif openness > 0.6 and neuroticism < 0.5:
            return "Curioso e Equilibrado"
        elif extraversion < 0.4 and conscientiousness > 0.6:
            return "Introvertido e Focado"
        elif neuroticism > 0.6:
            return "Sensível e Emotivo"
        else:
            return "Equilibrado e Adaptável"
    
    def _calculate_trait_balance(self, traits: Dict[PersonalityTrait, float]) -> float:
        """Calcula equilíbrio geral dos traços (0-1)"""
        
        values = list(traits.values())
        if not values:
            return 0.5
        
        # Calcular desvio padrão
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        std_dev = math.sqrt(variance)
        
        # Converter para score de equilíbrio (menor desvio = mais equilibrado)
        balance_score = 1.0 - min(1.0, std_dev * 2)
        
        return balance_score
    
    def _predict_emotional_response(self, scenario: str, traits: Dict[PersonalityTrait, float]) -> str:
        """Prediz resposta emocional a um cenário"""
        
        neuroticism = traits.get(PersonalityTrait.NEUROTICISM, 0.5)
        extraversion = traits.get(PersonalityTrait.EXTRAVERSION, 0.5)
        
        if neuroticism > 0.7:
            return "Reação emocional intensa"
        elif neuroticism < 0.3:
            return "Resposta emocional estável"
        elif extraversion > 0.7:
            return "Expressão emocional aberta"
        else:
            return "Resposta emocional moderada"
    
    def _predict_behavioral_tendency(self, scenario: str, traits: Dict[PersonalityTrait, float]) -> str:
        """Prediz tendência comportamental"""
        
        conscientiousness = traits.get(PersonalityTrait.CONSCIENTIOUSNESS, 0.5)
        openness = traits.get(PersonalityTrait.OPENNESS, 0.5)
        
        if conscientiousness > 0.7:
            return "Abordagem sistemática e planejada"
        elif openness > 0.7:
            return "Exploração criativa de opções"
        else:
            return "Abordagem equilibrada"
    
    def _predict_decision_style(self, scenario: str, traits: Dict[PersonalityTrait, float]) -> str:
        """Prediz estilo de tomada de decisão"""
        
        conscientiousness = traits.get(PersonalityTrait.CONSCIENTIOUSNESS, 0.5)
        neuroticism = traits.get(PersonalityTrait.NEUROTICISM, 0.5)
        
        if conscientiousness > 0.7 and neuroticism < 0.4:
            return "Decisões ponderadas e confiantes"
        elif neuroticism > 0.6:
            return "Decisões cautelosas e hesitantes"
        else:
            return "Decisões equilibradas"
    
    def _predict_social_approach(self, scenario: str, traits: Dict[PersonalityTrait, float]) -> str:
        """Prediz abordagem social"""
        
        extraversion = traits.get(PersonalityTrait.EXTRAVERSION, 0.5)
        agreeableness = traits.get(PersonalityTrait.AGREEABLENESS, 0.5)
        
        if extraversion > 0.7 and agreeableness > 0.6:
            return "Abordagem social ativa e cooperativa"
        elif extraversion < 0.4:
            return "Abordagem social reservada"
        elif agreeableness > 0.7:
            return "Abordagem social empática"
        else:
            return "Abordagem social moderada"
    
    def _predict_stress_response(self, scenario: str, traits: Dict[PersonalityTrait, float]) -> str:
        """Prediz resposta ao stress"""
        
        neuroticism = traits.get(PersonalityTrait.NEUROTICISM, 0.5)
        conscientiousness = traits.get(PersonalityTrait.CONSCIENTIOUSNESS, 0.5)
        
        if neuroticism > 0.7:
            return "Alta sensibilidade ao stress"
        elif conscientiousness > 0.7:
            return "Gestão estruturada do stress"
        else:
            return "Resposta moderada ao stress"
    
    def _calculate_prediction_confidence(self, traits: Dict[PersonalityTrait, float]) -> float:
        """Calcula confiança da predição baseada na clareza dos traços"""
        
        # Confiança baseada na força dos traços dominantes
        max_trait_value = max(traits.values()) if traits else 0.5
        trait_clarity = abs(max_trait_value - 0.5) * 2  # 0-1
        
        # Confiança baseada no equilíbrio
        balance = self._calculate_trait_balance(traits)
        
        # Combinar fatores
        confidence = (trait_clarity * 0.7) + (balance * 0.3)
        
        return min(1.0, confidence)
    
    async def _create_initial_profile(self) -> PersonalityProfile:
        """Cria perfil inicial de personalidade"""
        
        # Traços iniciais equilibrados com pequenas variações
        initial_traits = {
            PersonalityTrait.OPENNESS: 0.6,
            PersonalityTrait.CONSCIENTIOUSNESS: 0.5,
            PersonalityTrait.EXTRAVERSION: 0.4,
            PersonalityTrait.AGREEABLENESS: 0.7,
            PersonalityTrait.NEUROTICISM: 0.3,
            PersonalityTrait.CURIOSITY: 0.8,
            PersonalityTrait.CREATIVITY: 0.6,
            PersonalityTrait.EMPATHY: 0.7,
            PersonalityTrait.ADAPTABILITY: 0.6,
            PersonalityTrait.PERSISTENCE: 0.5
        }
        
        return PersonalityProfile(
            traits=initial_traits,
            dominant_traits=self._identify_dominant_traits(initial_traits),
            personality_type=self._determine_personality_type(initial_traits),
            last_updated=datetime.now(),
            evolution_history=[]
        )
    
    async def _save_personality_profile(self, profile: PersonalityProfile) -> None:
        """Salva perfil de personalidade na base de dados"""
        if not self.db.connection:
            await self.db.connect()
        
        cursor = self.db.connection.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO personality_profiles 
            (id, traits, dominant_traits, personality_type, last_updated, evolution_history)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(uuid4()),
            json.dumps({k.value: v for k, v in profile.traits.items()}),
            json.dumps([t.value for t in profile.dominant_traits]),
            profile.personality_type,
            profile.last_updated.isoformat(),
            json.dumps(profile.evolution_history)
        ))
        
        self.db.connection.commit()
    
    async def _load_current_profile(self) -> Optional[PersonalityProfile]:
        """Carrega perfil atual da base de dados"""
        if not self.db.connection:
            await self.db.connect()
        
        cursor = self.db.connection.cursor()
        cursor.execute("""
            SELECT * FROM personality_profiles 
            ORDER BY last_updated DESC 
            LIMIT 1
        """)
        
        row = cursor.fetchone()
        if not row:
            return None
        
        traits_data = json.loads(row["traits"])
        traits = {PersonalityTrait(k): v for k, v in traits_data.items()}
        
        dominant_traits_data = json.loads(row["dominant_traits"])
        dominant_traits = [PersonalityTrait(t) for t in dominant_traits_data]
        
        return PersonalityProfile(
            traits=traits,
            dominant_traits=dominant_traits,
            personality_type=row["personality_type"],
            last_updated=datetime.fromisoformat(row["last_updated"]),
            evolution_history=json.loads(row["evolution_history"])
        )


# Instância global do serviço de personalidade
personality_service = PersonalityService()