# 🚀 Guia de Deployment - Tamagotchi-IA

Este guia fornece instruções completas para fazer o deploy do sistema Tamagotchi-IA em diferentes ambientes.

## 📋 Índice

- [Pré-requisitos](#pré-requisitos)
- [Desenvolvimento](#desenvolvimento)
- [Produção](#produção)
- [Monitoramento](#monitoramento)
- [Backup e Recuperação](#backup-e-recuperação)
- [Troubleshooting](#troubleshooting)
- [Manutenção](#manutenção)

## 🔧 Pré-requisitos

### Hardware Mínimo

**Desenvolvimento:**
- CPU: 4 cores
- RAM: 8GB
- Armazenamento: 20GB
- GPU: Opcional (para aceleração)

**Produção:**
- CPU: 8 cores
- RAM: 16GB
- Armazenamento: 100GB SSD
- GPU: Recomendado (NVIDIA com CUDA)

### Software

- Docker 24.0+
- Docker Compose 2.0+
- Git
- Python 3.11+ (para scripts de setup)
- Curl (para testes)

### Portas Necessárias

- `8000`: Backend FastAPI
- `3210`: Lobe Chat Frontend
- `11434`: Ollama
- `8001`: ChromaDB
- `6379`: Redis
- `5432`: PostgreSQL
- `80/443`: Nginx (produção)
- `3000`: Grafana (monitoramento)
- `9090`: Prometheus (monitoramento)

## 🛠️ Desenvolvimento

### Setup Rápido

1. **Clone o repositório:**
```bash
git clone <repository-url>
cd tamagotchi-ia
```

2. **Execute o script de setup:**
```bash
python scripts/setup.py
```

3. **Inicie o ambiente de desenvolvimento:**
```bash
python scripts/start_dev.py
```

4. **Teste o sistema:**
```bash
python scripts/test_system.py
```

### URLs de Desenvolvimento

- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Plugin UI**: http://localhost:8000/plugin/ui
- **Ollama**: http://localhost:11434
- **ChromaDB**: http://localhost:8001

### Configuração Manual

Se preferir configurar manualmente:

1. **Copie o arquivo de ambiente:**
```bash
cp .env.example .env
```

2. **Inicie a infraestrutura:**
```bash
docker compose -f docker-compose.dev.yml up -d
```

3. **Instale dependências do backend:**
```bash
cd backend
pip install -r requirements.txt
```

4. **Inicie o backend:**
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 🏭 Produção

### Preparação

1. **Clone o repositório no servidor:**
```bash
git clone <repository-url>
cd tamagotchi-ia
```

2. **Configure variáveis de ambiente:**
```bash
cp deploy/.env.prod.example deploy/.env.prod
nano deploy/.env.prod
```

**⚠️ IMPORTANTE**: Altere todas as senhas e chaves secretas!

### Variáveis Críticas

```bash
# Segurança
SECRET_KEY=sua-chave-secreta-forte-aqui
REDIS_PASSWORD=senha-redis-forte
POSTGRES_PASSWORD=senha-postgres-forte
NEXTAUTH_SECRET=chave-nextauth-forte
GRAFANA_PASSWORD=senha-grafana-forte

# Domínio
NEXTAUTH_URL=https://seudominio.com
CORS_ORIGINS=["https://seudominio.com"]
```

### Deploy Automatizado

```bash
chmod +x deploy/scripts/deploy.sh
./deploy/scripts/deploy.sh production
```

### Deploy Manual

1. **Build das imagens:**
```bash
docker build -t tamagotchi-backend:latest ./backend
```

2. **Configurar SSL:**
```bash
mkdir -p deploy/nginx/ssl
# Copie seus certificados SSL para deploy/nginx/ssl/
```

3. **Iniciar serviços:**
```bash
cd deploy
docker-compose -f docker-compose.prod.yml up -d
```

4. **Configurar modelos Ollama:**
```bash
docker exec tamagotchi-ollama-prod ollama pull llama3.2:3b
docker exec tamagotchi-ollama-prod ollama pull nomic-embed-text
```

### Configuração do Nginx

O Nginx está configurado para:
- Redirecionamento HTTP → HTTPS
- Proxy reverso para todos os serviços
- Rate limiting
- Compressão gzip
- Headers de segurança
- Cache de arquivos estáticos

### SSL/TLS

**Desenvolvimento:**
```bash
# Certificados auto-assinados são gerados automaticamente
```

**Produção:**
```bash
# Use Let's Encrypt ou certificados válidos
certbot --nginx -d seudominio.com
```

## 📊 Monitoramento

### Grafana

Acesse: `https://monitoring.seudominio.com`

**Dashboards incluídos:**
- Sistema geral
- Performance da API
- Estado do Tamagotchi
- Uso de recursos

### Prometheus

Métricas coletadas:
- Latência da API
- Uso de CPU/RAM
- Estado dos serviços
- Interações do Tamagotchi

### Logs

```bash
# Logs em tempo real
docker-compose -f docker-compose.prod.yml logs -f

# Logs específicos
docker logs tamagotchi-backend-prod
docker logs tamagotchi-ollama-prod
```

### Alertas

Configure alertas no Grafana para:
- Serviços offline
- Alto uso de recursos
- Erros na API
- Falhas de autenticação

## 💾 Backup e Recuperação

### Backup Automático

O script de deploy cria backups automaticamente:

```bash
# Backup manual
./deploy/scripts/backup.sh

# Backups são salvos em ./backups/
```

### Dados Importantes

- **ChromaDB**: Vetores e documentos
- **PostgreSQL**: Dados do Lobe Chat
- **Redis**: Cache e sessões
- **Uploads**: Arquivos enviados

### Recuperação

```bash
# Restaurar backup
./deploy/scripts/restore.sh backup_20240101_120000.tar.gz
```

### Backup Incremental

Configure cron para backups regulares:

```bash
# Adicione ao crontab
0 2 * * * /path/to/tamagotchi-ia/deploy/scripts/backup.sh
```

## 🔍 Troubleshooting

### Problemas Comuns

**1. Ollama não responde:**
```bash
# Verificar logs
docker logs tamagotchi-ollama-prod

# Reiniciar serviço
docker restart tamagotchi-ollama-prod

# Verificar modelos
docker exec tamagotchi-ollama-prod ollama list
```

**2. ChromaDB com erro:**
```bash
# Verificar permissões
docker exec tamagotchi-chromadb-prod ls -la /chroma

# Limpar dados (CUIDADO!)
docker volume rm tamagotchi_chromadb_data
```

**3. Backend com erro 500:**
```bash
# Verificar logs detalhados
docker logs tamagotchi-backend-prod --tail 100

# Verificar variáveis de ambiente
docker exec tamagotchi-backend-prod env | grep TAMAGOTCHI
```

**4. Plugin não carrega no Lobe Chat:**
```bash
# Verificar URL do manifesto
curl http://localhost:8000/plugin/manifest.json

# Verificar CORS
curl -H "Origin: http://localhost:3210" http://localhost:8000/health
```

### Comandos de Diagnóstico

```bash
# Status geral
docker ps
docker-compose -f docker-compose.prod.yml ps

# Uso de recursos
docker stats

# Rede
docker network ls
docker network inspect tamagotchi_tamagotchi-network

# Volumes
docker volume ls
docker volume inspect tamagotchi_chromadb_data
```

### Logs Estruturados

```bash
# Filtrar por nível
docker logs tamagotchi-backend-prod 2>&1 | grep ERROR

# Filtrar por timestamp
docker logs tamagotchi-backend-prod --since="2024-01-01T12:00:00"

# Seguir logs em tempo real
docker logs tamagotchi-backend-prod -f --tail 50
```

## 🔧 Manutenção

### Atualizações

1. **Backup antes de atualizar:**
```bash
./deploy/scripts/backup.sh
```

2. **Atualizar código:**
```bash
git pull origin main
```

3. **Rebuild e redeploy:**
```bash
./deploy/scripts/deploy.sh production
```

### Limpeza

```bash
# Limpar imagens não utilizadas
docker image prune -a

# Limpar volumes órfãos
docker volume prune

# Limpar containers parados
docker container prune
```

### Otimização

**Performance do Ollama:**
```bash
# Configurar GPU
docker-compose -f docker-compose.prod.yml up -d --force-recreate ollama
```

**Otimização do ChromaDB:**
```bash
# Compactar banco
docker exec tamagotchi-chromadb-prod chroma utils compact
```

### Monitoramento de Recursos

```bash
# Script de monitoramento
cat > monitor.sh << 'EOF'
#!/bin/bash
while true; do
    echo "=== $(date) ==="
    docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}"
    echo ""
    sleep 60
done
EOF

chmod +x monitor.sh
./monitor.sh
```

### Rotação de Logs

Configure logrotate:

```bash
cat > /etc/logrotate.d/tamagotchi << 'EOF'
/var/lib/docker/containers/*/*-json.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 0644 root root
}
EOF
```

## 🆘 Suporte

### Contatos

- **Documentação**: Este arquivo
- **Issues**: GitHub Issues
- **Logs**: Verifique sempre os logs primeiro

### Informações para Suporte

Ao reportar problemas, inclua:

1. **Versão do sistema**
2. **Logs relevantes**
3. **Configuração de ambiente**
4. **Passos para reproduzir**
5. **Comportamento esperado vs atual**

### Coleta de Informações

```bash
# Script de diagnóstico
./deploy/scripts/collect-info.sh > diagnostic-info.txt
```

---

**🎉 Parabéns! Seu Tamagotchi-IA está pronto para produção!**

Para mais informações, consulte a [documentação principal](README.md) ou abra uma issue no GitHub.