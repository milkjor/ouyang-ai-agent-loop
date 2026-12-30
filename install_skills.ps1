<#
.SYNOPSIS
  一键安装 Ouyang AI Agent Loop 全部模块化 Skills（当前 7 套）到当前用户的全局 Agent 技能目录 (~/.agents/skills/)。
#>
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$skillsSrc = Join-Path $scriptRoot "03_可安装Skills套件"
$targetRoot = Join-Path $env:USERPROFILE ".agents\skills"

if (-not (Test-Path $skillsSrc)) {
    Write-Error "未找到技能源目录：$skillsSrc，请确保解压完整后再运行本脚本。"
    exit 1
}

New-Item -ItemType Directory -Path $targetRoot -Force | Out-Null
$resolvedTargetRoot = (Resolve-Path $targetRoot).Path.TrimEnd('\') + '\'

$installed = @()
Get-ChildItem -Path $skillsSrc -Directory | ForEach-Object {
    $dest = Join-Path $targetRoot $_.Name
    if (Test-Path $dest) {
        $resolvedDest = (Resolve-Path $dest).Path
        if ($resolvedDest.StartsWith($resolvedTargetRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
            Remove-Item -Path $resolvedDest -Recurse -Force
        }
        else {
            throw "Refusing to remove unexpected path outside target root: $resolvedDest"
        }
    }
    Copy-Item -Path $_.FullName -Destination $dest -Recurse -Force
    $installed += $_.Name
    Write-Host "[OK] 已安装 Skill: $($_.Name) -> $dest" -ForegroundColor Green
}

Write-Host ""
Write-Host "全部 $($installed.Count) 套 Skills 安装完成！" -ForegroundColor Cyan
Write-Host "你现在可以在 Antigravity / Claude Code / Codex 中直接唤起：" -ForegroundColor Yellow
$installed | ForEach-Object { Write-Host "  - $_" }
