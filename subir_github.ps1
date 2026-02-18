# Script para subir o projeto ao GitHub
# Execute no PowerShell, dentro da pasta do projeto: .\subir_github.ps1

# Inicializa git se ainda nao existir
if (-not (Test-Path .git)) { git init }

# Configura para SEMPRE pedir credenciais (nao usa conta salva)
git config credential.helper ""

# Adiciona todos os arquivos
git add .

# Status para conferir
git status

# Commit
git commit -m "PEX III: Análise de Mercado e Expansão por Geolocalização"

# Renomeia branch para main (se necessário)
git branch -M main

# Remove remote antigo se existir (evita conflito)
git remote remove origin 2>$null

# Adiciona o repositório
git remote add origin https://github.com/CodeWithBreno/projetoDeExtens-o3.git

# Push - vai pedir usuário e senha/token
Write-Host ""
Write-Host ">>> O GitHub vai solicitar suas credenciais." -ForegroundColor Yellow
Write-Host ">>> Use seu USUARIO do GitHub e um PERSONAL ACCESS TOKEN como senha (nao use sua senha normal)." -ForegroundColor Yellow
Write-Host ">>> Crie um token em: https://github.com/settings/tokens" -ForegroundColor Cyan
Write-Host ""
git push -u origin main
