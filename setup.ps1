# setup.ps1 -- Organise le dossier SEPULTA-V2 pour Claude Code
# A executer DEPUIS le dossier SEPULTA-V2, apres avoir copie ce kit dedans.
# Usage : dans le terminal VS Code : .\setup.ps1

Write-Host "=== Organisation du projet SEPULTA-V2 ===" -ForegroundColor Cyan

$folders = @("backend", "frontend", "docs", ".claude\skills")
foreach ($f in $folders) {
    if (-not (Test-Path $f)) {
        New-Item -ItemType Directory -Path $f -Force | Out-Null
        Write-Host "Cree : $f" -ForegroundColor Green
    } else {
        Write-Host "Existe deja : $f" -ForegroundColor Yellow
    }
}

$docsFolder = Join-Path (Get-Location) "docs"
$cdc = Get-ChildItem -Path . -Filter "*Cahier*Charges*.pdf" -ErrorAction SilentlyContinue
if ($cdc) {
    Move-Item $cdc.FullName $docsFolder -Force
    Write-Host "Cahier des charges deplace vers docs" -ForegroundColor Green
} else {
    Write-Host "ATTENTION: Cahier des charges PDF introuvable a la racine, place-le manuellement dans docs" -ForegroundColor Red
}

$skillPath = Join-Path (Get-Location) ".claude\skills\ui-ux-pro-max"
if (-not (Test-Path $skillPath)) {
    Write-Host "Clonage du skill ui-ux-pro-max..." -ForegroundColor Cyan
    git clone https://github.com/nextlevelbuilder/ui-ux-pro-max-skill.git $skillPath
} else {
    Write-Host "Skill ui-ux-pro-max deja present." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=== Structure finale ===" -ForegroundColor Cyan
Get-ChildItem -Recurse -Depth 2 | Where-Object { $_.FullName -notmatch "\.git" } | ForEach-Object {
    Write-Host $_.FullName
}

Write-Host ""
Write-Host "=== Pret ===" -ForegroundColor Green
Write-Host "1. Verifie que docs\Cahier_des_Charges_GI2_2026.pdf est bien present."
Write-Host "2. Verifie que assets\logo\ contient bien les fichiers du logo."
Write-Host "3. Lance : claude"
Write-Host "4. Colle le contenu de BRIEF_MAITRE_SEPULTA_V2.md comme premier message."
