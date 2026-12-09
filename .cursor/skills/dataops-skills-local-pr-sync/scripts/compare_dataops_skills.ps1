# Compare Data Ops / SKRULL / ADINC team skills: local junction vs ads-dataenb-dataops-skills (main).
# Excludes only ADIA/Analytics skills (see $AnalyticsExclude). Output: JSON.

[CmdletBinding()]
param(
    [string]$LocalRoot = $(if ($env:DATAOPS_SKILLS_LOCAL) { $env:DATAOPS_SKILLS_LOCAL } else { Join-Path $env:USERPROFILE '.cursor\skills' }),
    [string]$RepoRoot = $(if ($env:DATAOPS_SKILLS_REPO) { $env:DATAOPS_SKILLS_REPO } else { Join-Path $env:USERPROFILE 'Documents\AWS\Azure\ads-dataenb-dataops-skills' }),
    [switch]$Pull,
    [switch]$Strict
)

$ErrorActionPreference = 'Stop'

# Never scan or PR these (ADIA / Analytics — other repos).
$AnalyticsExclude = @(
    'adia-status-report',
    'analytics-status-report',
    'jira-adia-tickets',
    'rds-query',
    'analytics-scripts-sync'
)

$StandaloneDataOpsSkillNames = @(
    'analyze-pd',
    'pd-triage',
    'runbook-lookup',
    'pagerduty-incident-identity',
    'confluence-adinc-history',
    'pipeline-docs-audit'
)

$ExcludeRelative = @(
    '.env',
    '.DS_Store'
)

function Test-AnalyticsExcluded([string]$name) {
    return $AnalyticsExclude -contains $name
}

function Test-LocalDataOpsOrSkrullName([string]$name) {
    if (Test-AnalyticsExcluded $name) { return $false }
    if ($name -match '^(dataops-|jira-skrull-|jira-adinc-|adinc-|oncall-handoff)') { return $true }
    if ($StandaloneDataOpsSkillNames -contains $name) { return $true }
    return $false
}

function Test-ExcludedRelativePath([string]$rel) {
    $norm = $rel -replace '\\', '/'
    if ($ExcludeRelative -contains $norm) { return $true }
    if ($norm -match '(^|/)(__pycache__|node_modules)(/|$)') { return $true }
    if ($norm -match '\.pyc$') { return $true }
    return $false
}

function Get-NormalizedFileHash([string]$path) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { return $null }
    $text = [IO.File]::ReadAllText($path)
    $text = $text -replace "`r`n", "`n" -replace "`r", "`n"
    $bytes = [Text.Encoding]::UTF8.GetBytes($text)
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        return ([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-', '').ToLower()
    } finally {
        $sha.Dispose()
    }
}

function Get-RelFiles([string]$root) {
    if (-not (Test-Path -LiteralPath $root -PathType Container)) { return @() }
    $files = Get-ChildItem -LiteralPath $root -Recurse -File -Force -ErrorAction SilentlyContinue
    $out = @()
    foreach ($f in $files) {
        $rel = $f.FullName.Substring($root.Length).TrimStart('\', '/')
        if (Test-ExcludedRelativePath $rel) { continue }
        $out += $rel
    }
    return ($out | Sort-Object -Unique)
}

function Compare-Directories([string]$localDir, [string]$repoDir) {
    $localFiles = if (Test-Path $localDir) { Get-RelFiles $localDir } else { @() }
    $repoFiles = if (Test-Path $repoDir) { Get-RelFiles $repoDir } else { @() }
    $all = ($localFiles + $repoFiles) | Sort-Object -Unique

    $addedLocal = @()
    $removedLocal = @()
    $changed = @()

    foreach ($rel in $all) {
        $lp = Join-Path $localDir $rel
        $rp = Join-Path $repoDir $rel
        $lh = if (Test-Path -LiteralPath $lp) { Get-NormalizedFileHash $lp } else { $null }
        $rh = if (Test-Path -LiteralPath $rp) { Get-NormalizedFileHash $rp } else { $null }

        if ($null -eq $lh -and $null -ne $rh) { $removedLocal += $rel; continue }
        if ($null -ne $lh -and $null -eq $rh) { $addedLocal += $rel; continue }
        if ($lh -ne $rh) { $changed += $rel }
    }

    return @{
        addedInLocal   = $addedLocal
        onlyInRepo     = $removedLocal
        changed        = $changed
        localFileCount = $localFiles.Count
        repoFileCount  = $repoFiles.Count
    }
}

$repoSkillsRoot = Join-Path $RepoRoot 'ads-dataops-skills\skills'
$mainSha = $null
$repoWarnings = @()

if (-not (Test-Path -LiteralPath $RepoRoot)) {
    $repoWarnings += "Repo clone missing at $RepoRoot — run: gh repo clone AdPlatformV2/ads-dataenb-dataops-skills `"$RepoRoot`""
} elseif (-not (Test-Path -LiteralPath (Join-Path $RepoRoot '.git'))) {
    $repoWarnings += "Path exists but is not a git repo: $RepoRoot"
} else {
    if ($Pull) {
        $env:GH_HOST = 'github.twdcgrid.net'
        $prevEap = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        git -C $RepoRoot fetch origin 2>&1 | Out-Null
        git -C $RepoRoot checkout main 2>&1 | Out-Null
        git -C $RepoRoot pull origin main 2>&1 | Out-Null
        $ErrorActionPreference = $prevEap
        Remove-Item Env:GH_HOST -ErrorAction SilentlyContinue
    }
    $mainSha = (git -C $RepoRoot rev-parse HEAD 2>$null)
    if (-not $mainSha) { $repoWarnings += 'Could not read HEAD in repo clone.' }
}

$repoSkillNames = @()
if (Test-Path -LiteralPath $repoSkillsRoot) {
    $repoSkillNames = @(Get-ChildItem -LiteralPath $repoSkillsRoot -Directory -ErrorAction SilentlyContinue | ForEach-Object { $_.Name })
}

$localSkillNames = @()
if (Test-Path -LiteralPath $LocalRoot) {
    $localSkillNames = @(Get-ChildItem -LiteralPath $LocalRoot -Directory -ErrorAction SilentlyContinue |
        ForEach-Object { $_.Name } |
        Where-Object { Test-LocalDataOpsOrSkrullName $_ })
}

$scanNames = @($repoSkillNames + $localSkillNames | Sort-Object -Unique | Where-Object { -not (Test-AnalyticsExcluded $_) })

$skillResults = @()

foreach ($name in $scanNames) {
    $localDir = Join-Path $LocalRoot $name
    $repoDir = Join-Path $repoSkillsRoot $name
    $localExists = Test-Path -LiteralPath $localDir -PathType Container
    $repoExists = Test-Path -LiteralPath $repoDir -PathType Container

    $status = 'in_sync'
    $diff = $null
    $teamCommitsWarning = $null

    if (-not $localExists -and $repoExists) {
        $status = 'local_missing'
    } elseif ($localExists -and -not $repoExists) {
        $status = 'new_local'
        $diff = Compare-Directories $localDir $repoDir
    } elseif ($localExists -and $repoExists) {
        $diff = Compare-Directories $localDir $repoDir
        $hasDiff = ($diff.addedInLocal.Count + $diff.onlyInRepo.Count + $diff.changed.Count) -gt 0
        if ($hasDiff) {
            $status = 'modified'
            if (Test-Path (Join-Path $RepoRoot '.git')) {
                $logLine = git -C $RepoRoot log -1 --format='%an|%h|%s' -- "ads-dataops-skills/skills/$name/" 2>$null
                if ($logLine -and $logLine -notmatch '^fcrivero\|' -and $logLine -notmatch '^Fernando') {
                    $teamCommitsWarning = "Team main last touched this folder: $logLine — your PR will overwrite repo copy with local."
                }
            }
        }
    }

    $changeCount = 0
    if ($null -ne $diff) {
        $changeCount = $diff.addedInLocal.Count + $diff.onlyInRepo.Count + $diff.changed.Count
    }

    $skillResults += [ordered]@{
        name                 = $name
        status               = $status
        localExists          = $localExists
        repoExists           = $repoExists
        changeCount          = $changeCount
        diff                 = $diff
        teamOverwriteWarning = $teamCommitsWarning
        selectableForPr      = ($localExists -and $status -in @('new_local', 'modified'))
    }
}

$analyticsPresent = @()
foreach ($a in $AnalyticsExclude) {
    if (Test-Path (Join-Path $LocalRoot $a)) { $analyticsPresent += $a }
}

$report = [ordered]@{
    generatedAtUtc      = (Get-Date).ToUniversalTime().ToString('o')
    localRoot           = $LocalRoot
    repoRoot            = $RepoRoot
    repoSkillsPath      = $repoSkillsRoot
    repoMainSha         = $mainSha
    repoWarnings        = $repoWarnings
    scanPolicy          = 'All skills under repo ads-dataops-skills/skills/ plus local folders matching Data Ops/SKRULL/ADINC names; excludes ADIA/Analytics only.'
    analyticsExcluded   = $AnalyticsExclude
    skillsScanned       = $scanNames.Count
    skills              = $skillResults
    analyticsSkipped    = $analyticsPresent
    summary             = [ordered]@{
        inSync       = @($skillResults | Where-Object { $_.status -eq 'in_sync' }).Count
        modified     = @($skillResults | Where-Object { $_.status -eq 'modified' }).Count
        newLocal     = @($skillResults | Where-Object { $_.status -eq 'new_local' }).Count
        localMissing = @($skillResults | Where-Object { $_.status -eq 'local_missing' }).Count
        selectable   = @($skillResults | Where-Object { $_.selectableForPr }).Count
    }
}

$report | ConvertTo-Json -Depth 8
if ($Strict -and $repoWarnings.Count -gt 0) { exit 2 }
exit 0