# Copy selected skill folders from local junction into team repo clone.

[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string[]]$SkillNames,
    [string]$LocalRoot = $(if ($env:DATAOPS_SKILLS_LOCAL) { $env:DATAOPS_SKILLS_LOCAL } else { Join-Path $env:USERPROFILE '.cursor\skills' }),
    [string]$RepoRoot = $(if ($env:DATAOPS_SKILLS_REPO) { $env:DATAOPS_SKILLS_REPO } else { Join-Path $env:USERPROFILE 'Documents\AWS\Azure\ads-dataenb-dataops-skills' }),
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$repoSkillsRoot = Join-Path $RepoRoot 'ads-dataops-skills\skills'

$AnalyticsExclude = @(
    'adia-status-report', 'analytics-status-report', 'jira-adia-tickets',
    'rds-query', 'analytics-scripts-sync'
)

$ScanListFile = Join-Path $PSScriptRoot 'fernando_scan_list.txt'
$allowed = @(Get-Content -LiteralPath $ScanListFile | ForEach-Object { $_.Trim() } | Where-Object { $_ -and $_ -notmatch '^\s*#' })

$copied = @()
$skipped = @()

foreach ($name in $SkillNames) {
    if ($AnalyticsExclude -contains $name) {
        $skipped += "$name (ADIA/Analytics — not ads-dataenb-dataops-skills)"
        continue
    }
    if ($allowed -notcontains $name) {
        $skipped += "$name (not on Fernando scan list — add to fernando_scan_list.txt if intentional)"
        continue
    }
    $src = Join-Path $LocalRoot $name
    $dst = Join-Path $repoSkillsRoot $name
    if (-not (Test-Path -LiteralPath $src -PathType Container)) {
        $skipped += "$name (local folder missing)"
        continue
    }
    if ($DryRun) {
        $copied += "$name (dry-run)"
        continue
    }
    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    robocopy $src $dst /E /XD __pycache__ node_modules /XF .env .DS_Store /NFL /NDL /NJH /NJS /NC /NS | Out-Null
    if ($LASTEXITCODE -gt 7) { throw "robocopy failed for $name with exit $LASTEXITCODE" }
    $copied += $name
}

[ordered]@{
    dryRun   = [bool]$DryRun
    copied   = $copied
    skipped  = $skipped
    repoRoot = $RepoRoot
} | ConvertTo-Json -Depth 4