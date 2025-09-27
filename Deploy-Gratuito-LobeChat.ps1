# Deploy Gratuito - Lobe Chat
# Versão PowerShell funcional

$Host.UI.RawUI.WindowTitle = "Deploy Gratuito - Lobe Chat"
Clear-Host

Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "              DEPLOY GRATUITO - LOBE CHAT                 " -ForegroundColor Yellow
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "OPCOES DE DEPLOY GRATUITO PERMANENTE:" -ForegroundColor Green
Write-Host ""

Write-Host "================================================================" -ForegroundColor Blue
Write-Host "                    1. VERCEL (RECOMENDADO)               " -ForegroundColor Yellow
Write-Host "================================================================" -ForegroundColor Blue
Write-Host ""
Write-Host "  VANTAGENS:" -ForegroundColor Green
Write-Host "  • Totalmente gratuito"
Write-Host "  • Deploy automatico via GitHub"
Write-Host "  • URL personalizada"
Write-Host "  • SSL automatico (HTTPS)"
Write-Host "  • Sem limite de tempo"
Write-Host ""
Write-Host "  COMO FAZER:" -ForegroundColor Cyan
Write-Host "  1. Crie conta em: https://vercel.com"
Write-Host "  2. Conecte seu GitHub"
Write-Host "  3. Faca fork do Lobe Chat"
Write-Host "  4. Deploy com 1 clique"
Write-Host ""

Write-Host "================================================================" -ForegroundColor Blue
Write-Host "                    2. RAILWAY                            " -ForegroundColor Yellow
Write-Host "================================================================" -ForegroundColor Blue
Write-Host ""
Write-Host "  VANTAGENS:" -ForegroundColor Green
Write-Host "  • 5 dolares gratis por mes"
Write-Host "  • Suporte a banco de dados"
Write-Host "  • Deploy via GitHub"
Write-Host "  • Facil configuracao"
Write-Host ""
Write-Host "  COMO FAZER:" -ForegroundColor Cyan
Write-Host "  1. Crie conta em: https://railway.app"
Write-Host "  2. Conecte GitHub"
Write-Host "  3. Deploy do repositorio"
Write-Host ""

Write-Host "================================================================" -ForegroundColor Blue
Write-Host "                    3. GITHUB PAGES + NETLIFY             " -ForegroundColor Yellow
Write-Host "================================================================" -ForegroundColor Blue
Write-Host ""
Write-Host "  VANTAGENS:" -ForegroundColor Green
Write-Host "  • Totalmente gratuito"
Write-Host "  • Integracao com GitHub"
Write-Host "  • Build automatico"
Write-Host ""
Write-Host "  COMO FAZER:" -ForegroundColor Cyan
Write-Host "  1. Crie conta em: https://netlify.com"
Write-Host "  2. Conecte repositorio GitHub"
Write-Host "  3. Configure build: npm run build"
Write-Host ""

Write-Host "================================================================" -ForegroundColor Blue
Write-Host "                    4. FIREBASE HOSTING                   " -ForegroundColor Yellow
Write-Host "================================================================" -ForegroundColor Blue
Write-Host ""
Write-Host "  VANTAGENS:" -ForegroundColor Green
Write-Host "  • Gratuito (ate 10GB)"
Write-Host "  • CDN global"
Write-Host "  • SSL automatico"
Write-Host ""
Write-Host "  COMO FAZER:" -ForegroundColor Cyan
Write-Host "  1. Crie projeto em: https://firebase.google.com"
Write-Host "  2. Instale Firebase CLI"
Write-Host "  3. firebase init hosting"
Write-Host "  4. firebase deploy"
Write-Host ""

Write-Host "RECOMENDACAO:" -ForegroundColor Yellow
Write-Host ""
Write-Host "Para uso pessoal: VERCEL (mais facil)" -ForegroundColor Green
Write-Host "Para projetos maiores: RAILWAY (com banco de dados)" -ForegroundColor Green
Write-Host "Para sites estaticos: NETLIFY" -ForegroundColor Green
Write-Host ""

Write-Host "Escolha uma opcao:" -ForegroundColor Cyan
Write-Host "[1] Abrir Vercel"
Write-Host "[2] Abrir Railway"
Write-Host "[3] Abrir Netlify"
Write-Host "[4] Abrir Firebase"
Write-Host "[5] Ver tutorial detalhado"
Write-Host "[6] Deploy automatico no Vercel"
Write-Host "[0] Sair"
Write-Host ""

$choice = Read-Host "Digite sua escolha (0-6)"

switch ($choice) {
    "1" { 
        Write-Host "Abrindo Vercel..." -ForegroundColor Green
        Start-Process "https://vercel.com"
    }
    "2" { 
        Write-Host "Abrindo Railway..." -ForegroundColor Green
        Start-Process "https://railway.app"
    }
    "3" { 
        Write-Host "Abrindo Netlify..." -ForegroundColor Green
        Start-Process "https://netlify.com"
    }
    "4" { 
        Write-Host "Abrindo Firebase..." -ForegroundColor Green
        Start-Process "https://firebase.google.com"
    }
    "5" { 
        Clear-Host
        Write-Host "================================================================" -ForegroundColor Cyan
        Write-Host "                  TUTORIAL DETALHADO                      " -ForegroundColor Yellow
        Write-Host "================================================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "DEPLOY NO VERCEL (PASSO A PASSO):" -ForegroundColor Green
        Write-Host ""
        Write-Host "1. Acesse: https://vercel.com"
        Write-Host "2. Clique em 'Sign up' e use sua conta GitHub"
        Write-Host "3. Autorize o Vercel a acessar seus repositorios"
        Write-Host "4. Clique em 'New Project'"
        Write-Host "5. Selecione o repositorio do Lobe Chat"
        Write-Host "6. Configure:"
        Write-Host "   - Framework Preset: Next.js"
        Write-Host "   - Build Command: npm run build"
        Write-Host "   - Output Directory: .next"
        Write-Host "7. Clique em 'Deploy'"
        Write-Host "8. Aguarde o build (2-5 minutos)"
        Write-Host "9. Sua URL estara pronta!"
        Write-Host ""
        Write-Host "CONFIGURACOES AVANCADAS:" -ForegroundColor Cyan
        Write-Host "- Variaveis de ambiente em Settings -> Environment Variables"
        Write-Host "- Dominio personalizado em Settings -> Domains"
        Write-Host "- SSL automatico ja incluido"
        Write-Host ""
        Read-Host "Pressione Enter para continuar"
    }
    "6" {
        Write-Host "Iniciando deploy automatico no Vercel..." -ForegroundColor Green
        Write-Host ""
        Write-Host "Verificando pre-requisitos..." -ForegroundColor Cyan
        
        # Verificar se o Git esta instalado
        try {
            $gitVersion = git --version
            Write-Host "Git encontrado: $gitVersion" -ForegroundColor Green
        }
        catch {
            Write-Host "Git nao encontrado. Instale em: https://git-scm.com" -ForegroundColor Red
            Read-Host "Pressione Enter para continuar"
            return
        }
        
        # Verificar se esta no diretorio do Lobe Chat
        if (Test-Path "lobe-chat") {
            Write-Host "Diretorio Lobe Chat encontrado" -ForegroundColor Green
            
            Write-Host ""
            Write-Host "Para fazer deploy no Vercel:" -ForegroundColor Yellow
            Write-Host "1. Faca fork do repositorio oficial:"
            Write-Host "   https://github.com/lobehub/lobe-chat" -ForegroundColor Cyan
            Write-Host ""
            Write-Host "2. Ou use o template direto do Vercel:"
            Write-Host "   https://vercel.com/new/clone?repository-url=https://github.com/lobehub/lobe-chat" -ForegroundColor Cyan
            Write-Host ""
            
            $openTemplate = Read-Host "Deseja abrir o template do Vercel? (s/n)"
            if ($openTemplate -eq "s" -or $openTemplate -eq "S") {
                Start-Process "https://vercel.com/new/clone?repository-url=https://github.com/lobehub/lobe-chat"
            }
        }
        else {
            Write-Host "Diretorio Lobe Chat nao encontrado" -ForegroundColor Yellow
            Write-Host "Use o template direto do Vercel:" -ForegroundColor Cyan
            Write-Host "https://vercel.com/new/clone?repository-url=https://github.com/lobehub/lobe-chat"
            Start-Process "https://vercel.com/new/clone?repository-url=https://github.com/lobehub/lobe-chat"
        }
        
        Read-Host "Pressione Enter para continuar"
    }
    "0" { 
        Write-Host "Ate logo!" -ForegroundColor Green
        exit 
    }
    default { 
        Write-Host "Opcao invalida!" -ForegroundColor Red
        Read-Host "Pressione Enter para continuar"
    }
}

Write-Host ""
Write-Host "Script finalizado!" -ForegroundColor Green