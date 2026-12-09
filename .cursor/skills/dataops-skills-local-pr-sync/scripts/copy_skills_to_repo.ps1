# Copy selected skill folders from local junction into team repo clone (no delete of extra repo files).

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
    'adia-status-report',
    'analytics-status-report',
    'jira-adia-tickets',
    'rds-query',
    'analytics-scripts-sync'
)

$copied = @()
$skipped = @()

foreach ($name in $SkillNames) {
    if ($AnalyticsExclude -contains $name) {
        $skipped += "$name (ADIA/Analytics — use analytics or personal repo, not ads-dataenb-dataops-skills)"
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