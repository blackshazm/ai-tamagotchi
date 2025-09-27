"""
🔄 AI-TAMAGO MIGRATION SYSTEM
Sistema de migração para integrar AI-Tamago com o backend existente
"""

import sqlite3
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class MigrationResult:
    """Resultado de uma migração"""
    success: bool
    message: str
    affected_rows: int = 0
    errors: List[str] = None

class AITamagoMigrationManager:
    """Gerenciador de migrações do AI-Tamago"""
    
    def __init__(self, db_path: str = "ai_tamago.db"):
        self.db_path = Path(db_path)
        self.migrations_applied = []
        
    async def check_migration_status(self) -> Dict[str, bool]:
        """Verifica status das migrações"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Verifica se tabela de migrações existe
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='migration_history'
            """)
            
            if not cursor.fetchone():
                # Cria tabela de histórico de migrações
                cursor.execute("""
                    CREATE TABLE migration_history (
                        id TEXT PRIMARY KEY,
                        migration_name TEXT NOT NULL,
                        applied_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        success BOOLEAN NOT NULL,
                        details TEXT
                    )
                """)
                conn.commit()
            
            # Verifica migrações aplicadas
            cursor.execute("SELECT migration_name FROM migration_history WHERE success = TRUE")
            applied = [row[0] for row in cursor.fetchall()]
            
            migrations_status = {
                "create_ai_tamago_tables": "create_ai_tamago_tables" in applied,
                "migrate_existing_data": "migrate_existing_data" in applied,
                "create_indexes": "create_indexes" in applied,
                "setup_default_data": "setup_default_data" in applied
            }
            
            conn.close()
            return migrations_status
            
        except Exception as e:
            logger.error(f"Erro ao verificar status de migrações: {e}")
            return {}
    
    async def migrate_existing_tamagotchi_data(self) -> MigrationResult:
        """Migra dados existentes do Tamagotchi para o novo formato AI-Tamago"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            affected_rows = 0
            errors = []
            
            # 1. Migrar dados da tabela 'state' existente para emotional_states
            try:
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='state'")
                if cursor.fetchone():
                    cursor.execute("SELECT * FROM state ORDER BY id DESC LIMIT 1")
                    current_state = cursor.fetchone()
                    
                    if current_state:
                        # Mapear estado atual para estado emocional
                        emotion_mapping = {
                            "high_energy": "excitement",
                            "medium_energy": "calm", 
                            "low_energy": "boredom"
                        }
                        
                        # Determinar emoção baseada nos valores
                        energy = current_state[1] if len(current_state) > 1 else 0.5
                        happiness = current_state[2] if len(current_state) > 2 else 0.5
                        
                        if energy > 0.7 and happiness > 0.7:
                            primary_emotion = "excitement"
                        elif energy < 0.3:
                            primary_emotion = "boredom"
                        elif happiness > 0.7:
                            primary_emotion = "joy"
                        elif happiness < 0.3:
                            primary_emotion = "sadness"
                        else:
                            primary_emotion = "calm"
                        
                        # Inserir estado emocional migrado
                        emotion_id = f"migrated_emotion_{uuid.uuid4().hex[:8]}"
                        cursor.execute("""
                            INSERT INTO emotional_states 
                            (id, primary_emotion, intensity, valence, arousal, energia, 
                             sociabilidade, curiosidade, triggers, transition_reason)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            emotion_id, primary_emotion, 0.6,
                            happiness * 2 - 1,  # Converter para valence (-1 a 1)
                            energy * 2 - 1,     # Converter para arousal (-1 a 1)
                            energy, 0.5, 0.6,
                            json.dumps(["data_migration"]),
                            "Migração de dados existentes"
                        ))
                        affected_rows += 1
                        
            except Exception as e:
                errors.append(f"Erro ao migrar tabela 'state': {e}")
            
            # 2. Migrar dados da tabela 'profile' para personality_states
            try:
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='profile'")
                if cursor.fetchone():
                    cursor.execute("SELECT * FROM profile ORDER BY id DESC LIMIT 1")
                    current_profile = cursor.fetchone()
                    
                    if current_profile:
                        # Criar personalidade baseada no perfil existente
                        personality_id = f"migrated_personality_{uuid.uuid4().hex[:8]}"
                        
                        # Valores padrão baseados em um Tamagotchi amigável
                        cursor.execute("""
                            INSERT INTO personality_states 
                            (id, extroversao, abertura, conscienciosidade, amabilidade, neuroticismo,
                             curiosidade_intelectual, empatia, criatividade, humor, paciencia,
                             communication_style, topic_preferences, interaction_patterns,
                             evolution_history, environmental_factors, is_current)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            personality_id, 0.7, 0.8, 0.6, 0.8, 0.3,  # Big Five
                            0.9, 0.8, 0.7, 0.6, 0.7,  # Traços específicos
                            "friendly_curious",
                            json.dumps({
                                "conversas": 0.8,
                                "aprendizado": 0.9,
                                "humor": 0.6
                            }),
                            json.dumps({
                                "pergunta_frequencia": 0.7,
                                "empatia_nivel": 0.8
                            }),
                            json.dumps([{
                                "event": "migration",
                                "timestamp": datetime.now().isoformat(),
                                "description": "Personalidade criada durante migração"
                            }]),
                            json.dumps({}),
                            True
                        ))
                        affected_rows += 1
                        
            except Exception as e:
                errors.append(f"Erro ao migrar tabela 'profile': {e}")
            
            # 3. Criar pensamento inicial
            try:
                thought_id = f"initial_thought_{uuid.uuid4().hex[:8]}"
                cursor.execute("""
                    INSERT INTO thoughts 
                    (id, content, type, category, intensity, triggers, trigger_type,
                     is_shared, relevance_score)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    thought_id,
                    "Olá! Sou o AI-Tamago e acabei de acordar com novas capacidades emocionais e de pensamento. Estou curioso para conhecer você melhor!",
                    "curious",
                    "greeting",
                    0.8,
                    json.dumps(["system_upgrade", "migration"]),
                    "event",
                    True,
                    0.9
                ))
                affected_rows += 1
                
            except Exception as e:
                errors.append(f"Erro ao criar pensamento inicial: {e}")
            
            # 4. Registrar migração
            migration_id = f"migration_{uuid.uuid4().hex[:8]}"
            cursor.execute("""
                INSERT INTO migration_history 
                (id, migration_name, success, details)
                VALUES (?, ?, ?, ?)
            """, (
                migration_id,
                "migrate_existing_data",
                len(errors) == 0,
                json.dumps({
                    "affected_rows": affected_rows,
                    "errors": errors,
                    "timestamp": datetime.now().isoformat()
                })
            ))
            
            conn.commit()
            conn.close()
            
            if errors:
                return MigrationResult(
                    success=False,
                    message=f"Migração concluída com {len(errors)} erros",
                    affected_rows=affected_rows,
                    errors=errors
                )
            else:
                return MigrationResult(
                    success=True,
                    message=f"Migração concluída com sucesso. {affected_rows} registros migrados.",
                    affected_rows=affected_rows
                )
                
        except Exception as e:
            logger.error(f"Erro durante migração: {e}")
            return MigrationResult(
                success=False,
                message=f"Erro durante migração: {e}",
                errors=[str(e)]
            )
    
    async def create_backup(self) -> str:
        """Cria backup do banco antes da migração"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = self.db_path.parent / f"backup_ai_tamago_{timestamp}.db"
            
            # Copia banco atual
            if self.db_path.exists():
                import shutil
                shutil.copy2(self.db_path, backup_path)
                logger.info(f"Backup criado: {backup_path}")
                return str(backup_path)
            else:
                logger.info("Banco não existe, backup não necessário")
                return ""
                
        except Exception as e:
            logger.error(f"Erro ao criar backup: {e}")
            raise
    
    async def run_full_migration(self) -> Dict[str, MigrationResult]:
        """Executa migração completa do AI-Tamago"""
        results = {}
        
        try:
            # 1. Criar backup
            backup_path = await self.create_backup()
            logger.info(f"Backup criado em: {backup_path}")
            
            # 2. Verificar status atual
            status = await self.check_migration_status()
            logger.info(f"Status das migrações: {status}")
            
            # 3. Importar e executar schema
            from .database_schema import init_ai_tamago_database
            
            if not status.get("create_ai_tamago_tables", False):
                try:
                    await init_ai_tamago_database()
                    results["create_tables"] = MigrationResult(
                        success=True,
                        message="Tabelas AI-Tamago criadas com sucesso"
                    )
                except Exception as e:
                    results["create_tables"] = MigrationResult(
                        success=False,
                        message=f"Erro ao criar tabelas: {e}",
                        errors=[str(e)]
                    )
            
            # 4. Migrar dados existentes
            if not status.get("migrate_existing_data", False):
                results["migrate_data"] = await self.migrate_existing_tamagotchi_data()
            
            # 5. Verificar integridade
            integrity_result = await self.verify_data_integrity()
            results["verify_integrity"] = integrity_result
            
            return results
            
        except Exception as e:
            logger.error(f"Erro na migração completa: {e}")
            results["error"] = MigrationResult(
                success=False,
                message=f"Erro na migração: {e}",
                errors=[str(e)]
            )
            return results
    
    async def verify_data_integrity(self) -> MigrationResult:
        """Verifica integridade dos dados após migração"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            checks = []
            errors = []
            
            # Verificar se há pelo menos um estado emocional
            cursor.execute("SELECT COUNT(*) FROM emotional_states")
            emotion_count = cursor.fetchone()[0]
            checks.append(f"Estados emocionais: {emotion_count}")
            if emotion_count == 0:
                errors.append("Nenhum estado emocional encontrado")
            
            # Verificar se há personalidade atual
            cursor.execute("SELECT COUNT(*) FROM personality_states WHERE is_current = TRUE")
            current_personality = cursor.fetchone()[0]
            checks.append(f"Personalidade atual: {current_personality}")
            if current_personality == 0:
                errors.append("Nenhuma personalidade atual definida")
            
            # Verificar integridade referencial
            cursor.execute("""
                SELECT COUNT(*) FROM thoughts t 
                LEFT JOIN emotional_states e ON t.emotional_state_id = e.id 
                WHERE t.emotional_state_id IS NOT NULL AND e.id IS NULL
            """)
            orphaned_thoughts = cursor.fetchone()[0]
            if orphaned_thoughts > 0:
                errors.append(f"{orphaned_thoughts} pensamentos órfãos encontrados")
            
            # Verificar configurações do sistema
            cursor.execute("SELECT COUNT(*) FROM system_config")
            config_count = cursor.fetchone()[0]
            checks.append(f"Configurações do sistema: {config_count}")
            
            conn.close()
            
            if errors:
                return MigrationResult(
                    success=False,
                    message="Problemas de integridade encontrados",
                    errors=errors
                )
            else:
                return MigrationResult(
                    success=True,
                    message=f"Integridade verificada. Checks: {', '.join(checks)}"
                )
                
        except Exception as e:
            return MigrationResult(
                success=False,
                message=f"Erro na verificação de integridade: {e}",
                errors=[str(e)]
            )
    
    async def rollback_migration(self, backup_path: str) -> MigrationResult:
        """Faz rollback da migração usando backup"""
        try:
            if not Path(backup_path).exists():
                return MigrationResult(
                    success=False,
                    message="Arquivo de backup não encontrado",
                    errors=["Backup não existe"]
                )
            
            import shutil
            shutil.copy2(backup_path, self.db_path)
            
            return MigrationResult(
                success=True,
                message=f"Rollback concluído. Banco restaurado de {backup_path}"
            )
            
        except Exception as e:
            return MigrationResult(
                success=False,
                message=f"Erro no rollback: {e}",
                errors=[str(e)]
            )

# Instância global do gerenciador de migrações
migration_manager = AITamagoMigrationManager()

async def run_ai_tamago_migration():
    """Função principal para executar migração AI-Tamago"""
    logger.info("🔄 Iniciando migração AI-Tamago...")
    
    try:
        results = await migration_manager.run_full_migration()
        
        success_count = sum(1 for r in results.values() if r.success)
        total_count = len(results)
        
        if success_count == total_count:
            logger.info("✅ Migração AI-Tamago concluída com sucesso!")
        else:
            logger.warning(f"⚠️ Migração concluída com {total_count - success_count} problemas")
        
        # Log detalhado dos resultados
        for step, result in results.items():
            if result.success:
                logger.info(f"✅ {step}: {result.message}")
            else:
                logger.error(f"❌ {step}: {result.message}")
                if result.errors:
                    for error in result.errors:
                        logger.error(f"   - {error}")
        
        return results
        
    except Exception as e:
        logger.error(f"❌ Erro crítico na migração: {e}")
        raise

if __name__ == "__main__":
    import asyncio
    asyncio.run(run_ai_tamago_migration())