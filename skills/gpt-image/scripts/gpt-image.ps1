<#
.SYNOPSIS
  Генерация изображений через встроенный image_gen в Codex CLI (gpt-image-2, по подписке ChatGPT).

.DESCRIPTION
  Собирает задание для Codex, запускает его, вылавливает путь к сгенерированному файлу
  из вывода и копирует результат в нужное место. Codex сохраняет картинки в
  ~/.codex/generated_images/<uuid>/call_<id>.png и не может скопировать их сам
  (песочница блокирует), поэтому перенос делает этот скрипт.

.EXAMPLE
  .\gpt-image.ps1 -Prompt "a red fox in snow, cinematic" -Out "C:\out\fox.png"

.EXAMPLE
  .\gpt-image.ps1 -PromptFile "prompt.txt" -Out "out\kadr.png" -WorkDir "C:\proj" `
                  -Refs "refs\hero.png","refs\pack.jpeg" -RefMode match

.EXAMPLE
  .\gpt-image.ps1 -Jobs "jobs.json" -WorkDir "C:\proj"
#>
[CmdletBinding(DefaultParameterSetName = 'Single')]
param(
    [Parameter(ParameterSetName = 'Single')][string]$Prompt,
    [Parameter(ParameterSetName = 'Single')][string]$PromptFile,
    [Parameter(ParameterSetName = 'Single')][string]$Out,
    [Parameter(ParameterSetName = 'Single')][string[]]$Refs = @(),
    [Parameter(ParameterSetName = 'Single')][ValidateSet('match', 'material')][string]$RefMode = 'match',

    [Parameter(ParameterSetName = 'Batch', Mandatory = $true)][string]$Jobs,

    [string]$WorkDir,
    [string]$Size = 'landscape 16:9',
    [switch]$Force
)

$ErrorActionPreference = 'Stop'

function Assert-CodexReady {
    if (-not (Get-Command codex -ErrorAction SilentlyContinue)) {
        throw "codex CLI не найден. Установи: npm i -g @openai/codex"
    }
    $status = & codex login status 2>&1 | Out-String
    if ($status -notmatch 'Logged in') {
        throw "Codex не авторизован. Запусти 'codex login' и войди аккаунтом с подпиской ChatGPT."
    }
}

function New-TaskText {
    param([string]$PromptText, [string[]]$RefPaths, [string]$Mode, [string]$SizeText)

    $refSection = ''
    if ($RefPaths.Count -gt 0) {
        $list = ($RefPaths | ForEach-Object { "- $_" }) -join "`n"
        if ($Mode -eq 'material') {
            $note = @"
ВАЖНО: эти референсы приложены ТОЛЬКО как эталон материала, поверхности, палитры и фирменного оформления.
НЕ помещай изображённых на них персонажей в кадр — в этой сцене их нет. Бери с них исключительно
материал, цвета и оформление.
"@
        } else {
            $note = @"
ВАЖНО: то, что есть в кадре, должно точно соответствовать приложенным референсам — пропорции, черты,
детали костюма и аксессуаров, оформление упаковки. Референсы перечислены в том же порядке, в каком
персонажи и объекты названы в промпте.
"@
        }
        $refSection = @"

К генерации ПРИЛОЖИ как референсы (input images) эти файлы из текущей рабочей директории:
$list

$note
"@
    }

    return @"
Используй встроенный инструмент image_gen напрямую. НЕ пиши скриптов, НЕ используй API-ключи, curl,
python или node. НЕ пытайся копировать готовый файл и не запускай shell-команды — просто сгенерируй
изображение и выведи путь к нему.
$refSection
Размер: $SizeText, максимальное качество.

Промпт для image_gen — использовать дословно, ничего не сокращая:

$PromptText
"@
}

function Invoke-OneGeneration {
    param([string]$PromptText, [string[]]$RefPaths, [string]$Mode, [string]$Destination, [string]$Cwd, [string]$SizeText)

    # Референсы обязаны лежать внутри рабочей директории — иначе Codex до них не дотянется.
    foreach ($r in $RefPaths) {
        $full = if ([System.IO.Path]::IsPathRooted($r)) { $r } else { Join-Path $Cwd $r }
        if (-not (Test-Path -LiteralPath $full)) {
            throw "референс не найден: $full"
        }
    }

    $task = New-TaskText -PromptText $PromptText -RefPaths $RefPaths -Mode $Mode -SizeText $SizeText
    $log  = & codex exec -C $Cwd -s workspace-write --skip-git-repo-check $task 2>&1 | Out-String

    # Codex менял схему имён: раньше call_<id>.png, с 31.07.2026 — exec-<uuid>.png.
    # Принимаем оба, иначе путь не находится и генерация выглядит как ошибка,
    # хотя картинка на самом деле создана.
    $rx = '[A-Za-z]:\\[^\r\n"`'']*generated_images\\[^\\\r\n"`'']+\\(?:call_|exec-)[^\s"`'']+\.png'
    $m  = [regex]::Match($log, $rx)
    if (-not $m.Success) {
        # Сохраняем полный ответ Codex рядом с целевым файлом — иначе причину отказа (404 бэкенда, лимит, политика) не увидеть.
        try { $log | Out-File -Encoding UTF8 -LiteralPath ($Destination + ".codex-fail.log") } catch {}
        $hint = if ($log -match "404 Not Found") { " (бэкенд Codex отвечает 404 — сбой на стороне OpenAI, повторить позже)" } elseif ($log -match "(?i)rate|limit|подожди") { " (похоже на лимит квоты)" } else { "" }
        throw ("в выводе Codex нет пути к изображению" + $hint + "; лог: " + $Destination + ".codex-fail.log")
    }
    if (-not (Test-Path -LiteralPath $m.Value)) { throw "Codex сообщил путь, но файла нет: $($m.Value)" }

    $destDir = Split-Path -Parent $Destination
    if ($destDir -and -not (Test-Path -LiteralPath $destDir)) {
        New-Item -ItemType Directory -Force -Path $destDir | Out-Null
    }
    Copy-Item -LiteralPath $m.Value -Destination $Destination -Force
    return $Destination
}

Assert-CodexReady

# --- сборка списка задач -----------------------------------------------------
$queue = @()

if ($PSCmdlet.ParameterSetName -eq 'Batch') {
    if (-not (Test-Path -LiteralPath $Jobs)) { throw "файл задач не найден: $Jobs" }
    if (-not $WorkDir) { $WorkDir = Split-Path -Parent (Resolve-Path $Jobs) }
    $queue = Get-Content -Raw -Encoding UTF8 $Jobs | ConvertFrom-Json
} else {
    if (-not $Out) { throw "укажи -Out — куда положить результат" }
    if (-not $Prompt -and -not $PromptFile) { throw "укажи -Prompt или -PromptFile" }
    # -Out ещё не существует, поэтому берём его каталог как строку, а не через Resolve-Path
    if (-not $WorkDir) { $WorkDir = Split-Path -Parent $Out }
    if (-not $WorkDir) { $WorkDir = (Get-Location).Path }
    $queue = @([pscustomobject]@{
        prompt = $Prompt; promptFile = $PromptFile; out = $Out; refs = $Refs; refMode = $RefMode
    })
}

if (-not (Test-Path -LiteralPath $WorkDir)) { New-Item -ItemType Directory -Force -Path $WorkDir | Out-Null }
$WorkDir = (Resolve-Path -LiteralPath $WorkDir).Path
$done = 0; $skipped = 0; $failed = @()

foreach ($job in $queue) {
    $dest = if ([System.IO.Path]::IsPathRooted($job.out)) { $job.out } else { Join-Path $WorkDir $job.out }
    $name = Split-Path -Leaf $dest

    if ((Test-Path -LiteralPath $dest) -and -not $Force) {
        Write-Host "[$name] уже есть, пропускаю"; $skipped++; continue
    }

    $text = $job.prompt
    if (-not $text -and $job.promptFile) {
        $pf = if ([System.IO.Path]::IsPathRooted($job.promptFile)) { $job.promptFile } else { Join-Path $WorkDir $job.promptFile }
        if (-not (Test-Path -LiteralPath $pf)) { Write-Host "[$name] ОШИБКА: нет файла промпта $pf"; $failed += $name; continue }
        $text = Get-Content -Raw -Encoding UTF8 $pf
    }
    if (-not $text) { Write-Host "[$name] ОШИБКА: пустой промпт"; $failed += $name; continue }

    $jobRefs = @(); if ($job.refs) { $jobRefs = @($job.refs) }
    $jobMode = if ($job.refMode) { $job.refMode } else { 'match' }

    Write-Host "[$name] генерирую..."
    try {
        $path = Invoke-OneGeneration -PromptText $text -RefPaths $jobRefs -Mode $jobMode `
                                     -Destination $dest -Cwd $WorkDir -SizeText $Size
        Write-Host "[$name] готово -> $path"; $done++
    } catch {
        Write-Host "[$name] ОШИБКА: $($_.Exception.Message)"; $failed += $name
    }
}

Write-Host ""
Write-Host "итого: готово $done, пропущено $skipped, с ошибкой $($failed.Count)"
if ($failed.Count -gt 0) {
    Write-Host "не получилось: $($failed -join ', ')"
    Write-Host "перезапусти ту же команду — уже готовые кадры пропустятся, догенерится только остаток"
    exit 1
}
