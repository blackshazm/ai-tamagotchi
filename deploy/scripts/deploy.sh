#!/bin/bash

# Script de Deploy do Tamagotchi-IA
# Uso: ./deploy.sh [environment]

set -e

# Configurações
PROJECT_NAME="tamagotchi-ia"
ENVIRONMENT=${1:-production}
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$(dirname "$SCRIPT_DIR")")"
DEPLOY_DIR="$PROJECT_ROOT/deploy"

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Funções de log
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Verificar pré-requisitos
check_prerequisites() {
    log_info "Verificando pré-requisitos..."
    
    # Docker
    if ! command -v docker &> /dev/null; then
        log_error "Docker não encontrado. Instale o Docker primeiro."
        exit 1
    fi
    
    # Docker Compose
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        log_error "Docker Compose não encontrado. Instale o Docker Compose primeiro."
        exit 1
    fi
    
    # Arquivo de ambiente
    if [ ! -f "$DEPLOY_DIR/.env.prod" ]; then
        log_error "Arquivo .env.prod não encontrado em $DEPLOY_DIR"
        log_info "Copie .env.prod.example para .env.prod e configure as variáveis"
        exit 1
    fi
    
    log_success "Pré-requisitos verificados"
}

# Backup do banco de dados
backup_database() {
    log_info "Criando backup do banco de dados..."
    
    BACKUP_DIR="$PROJECT_ROOT/backups"
    mkdir -p "$BACKUP_DIR"
    
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    BACKUP_FILE="$BACKUP_DIR/backup_${TIMESTAMP}.tar.gz"
    
    # Backup dos volumes Docker
    docker run --rm \
        -v tamagotchi_chromadb_data:/data/chromadb \
        -v tamagotchi_postgres_data:/data/postgres \
        -v "$BACKUP_DIR":/backup \
        alpine:latest \
        tar czf "/backup/backup_${TIMESTAMP}.tar.gz" -C /data .
    
    log_success "Backup criado: $BACKUP_FILE"
}

# Build das imagens
build_images() {
    log_info "Construindo imagens Docker..."
    
    cd "$PROJECT_ROOT"
    
    # Build da imagem do backend
    docker build -t "${PROJECT_NAME}-backend:latest" ./backend
    
    log_success "Imagens construídas com sucesso"
}

# Deploy dos serviços
deploy_services() {
    log_info "Fazendo deploy dos serviços..."
    
    cd "$DEPLOY_DIR"
    
    # Parar serviços existentes
    docker-compose -f docker-compose.prod.yml down
    
    # Iniciar serviços
    docker-compose -f docker-compose.prod.yml up -d
    
    log_success "Serviços iniciados"
}

# Aguardar serviços ficarem prontos
wait_for_services() {
    log_info "Aguardando serviços ficarem prontos..."
    
    # Lista de serviços para verificar
    services=(
        "http://localhost:11434/api/tags:Ollama"
        "http://localhost:8001/api/v1/heartbeat:ChromaDB"
        "http://localhost:8000/health:Backend"
    )
    
    for service in "${services[@]}"; do
        IFS=':' read -r url name <<< "$service"
        
        log_info "Aguardando $name..."
        
        for i in {1..30}; do
            if curl -f -s "$url" > /dev/null 2>&1; then
                log_success "$name está pronto"
                break
            fi
            
            if [ $i -eq 30 ]; then
                log_error "$name não ficou pronto após 5 minutos"
                exit 1
            fi
            
            sleep 10
        done
    done
}

# Configurar modelos do Ollama
setup_ollama_models() {
    log_info "Configurando modelos do Ollama..."
    
    models=("llama3.2:3b" "nomic-embed-text")
    
    for model in "${models[@]}"; do
        log_info "Baixando modelo $model..."
        docker exec tamagotchi-ollama-prod ollama pull "$model"
    done
    
    log_success "Modelos configurados"
}

# Executar testes de saúde
run_health_checks() {
    log_info "Executando testes de saúde..."
    
    cd "$PROJECT_ROOT"
    
    # Executar script de teste
    if python scripts/test_system.py; then
        log_success "Todos os testes passaram"
    else
        log_error "Alguns testes falharam"
        exit 1
    fi
}

# Configurar SSL (se necessário)
setup_ssl() {
    log_info "Verificando configuração SSL..."
    
    SSL_DIR="$DEPLOY_DIR/nginx/ssl"
    
    if [ ! -f "$SSL_DIR/cert.pem" ] || [ ! -f "$SSL_DIR/key.pem" ]; then
        log_warning "Certificados SSL não encontrados"
        log_info "Gerando certificados auto-assinados para desenvolvimento..."
        
        mkdir -p "$SSL_DIR"
        
        openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
            -keyout "$SSL_DIR/key.pem" \
            -out "$SSL_DIR/cert.pem" \
            -subj "/C=BR/ST=State/L=City/O=Organization/CN=localhost"
        
        log_warning "ATENÇÃO: Use certificados válidos em produção!"
    fi
}

# Configurar monitoramento
setup_monitoring() {
    log_info "Configurando monitoramento..."
    
    # Criar arquivo de configuração do Prometheus se não existir
    PROMETHEUS_CONFIG="$DEPLOY_DIR/prometheus/prometheus.yml"
    
    if [ ! -f "$PROMETHEUS_CONFIG" ]; then
        mkdir -p "$(dirname "$PROMETHEUS_CONFIG")"
        
        cat > "$PROMETHEUS_CONFIG" << EOF
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'tamagotchi-backend'
    static_configs:
      - targets: ['backend:8000']
    metrics_path: '/metrics'
    
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']
EOF
    fi
    
    log_success "Monitoramento configurado"
}

# Função principal
main() {
    log_info "Iniciando deploy do Tamagotchi-IA ($ENVIRONMENT)"
    
    check_prerequisites
    
    if [ "$ENVIRONMENT" = "production" ]; then
        backup_database
    fi
    
    build_images
    setup_ssl
    setup_monitoring
    deploy_services
    wait_for_services
    setup_ollama_models
    run_health_checks
    
    log_success "Deploy concluído com sucesso!"
    log_info "URLs disponíveis:"
    log_info "  - Frontend: https://localhost/chat"
    log_info "  - API: https://localhost/api/v1"
    log_info "  - Docs: https://localhost/api/v1/docs"
    log_info "  - Monitoramento: https://monitoring.localhost"
    
    if [ "$ENVIRONMENT" = "production" ]; then
        log_warning "Lembre-se de:"
        log_warning "  1. Configurar DNS para apontar para este servidor"
        log_warning "  2. Usar certificados SSL válidos"
        log_warning "  3. Configurar backup automático"
        log_warning "  4. Monitorar logs e métricas"
    fi
}

# Executar função principal
main "$@"