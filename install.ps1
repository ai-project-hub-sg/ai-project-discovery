# ai-project-discovery installer
# Usage:
#   .\install.ps1                    # link skill into agent skill roots (junction/symlink, no copy)
#   .\install.ps1 -Force             # replace old copies or incorrect links
#   .\install.ps1 -Uninstall         # remove links (real directory copies are not deleted without -Force)
#   .\install.ps1 -TargetRoot <dir>  # custom skill root; repeatable
#
# Default runtime installs must run from a checkout of branch main.
# Set AI_PROJECT_DISCOVERY_ALLOW_NON_MAIN_SOURCE=1 only for explicit tests/exceptions.
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [switch]$Uninstall,
    [switch]$Force,
    [string[]]$TargetRoot = @()
)

$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
$skillName = 'ai-project-discovery'
$skillSrc = Join-Path $project "skill\$skillName"

if (-not (Test-Path (Join-Path $skillSrc 'SKILL.md'))) {
    throw "Missing skill definition: $skillSrc\SKILL.md"
}

function Assert-MainLinkSource {
    if ($Uninstall -or $TargetRoot.Count -gt 0) { return }
    if ($env:AI_PROJECT_DISCOVERY_ALLOW_NON_MAIN_SOURCE -eq '1') {
        Write-Warning 'non-main install source explicitly allowed by environment override'
        return
    }
    $git = Get-Command git -ErrorAction SilentlyContinue
    if (-not $git) { return }
    $previousErrorActionPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $insideOutput = @(& git -C $project rev-parse --is-inside-work-tree 2>$null)
        $insideExit = $LASTEXITCODE
        $branchOutput = @(& git -C $project rev-parse --abbrev-ref HEAD 2>$null)
        $branchExit = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $previousErrorActionPreference
    }
    if ($insideExit -ne 0 -or $insideOutput.Count -eq 0 -or $insideOutput[0].Trim() -ne 'true') { return }
    $branch = if ($branchOutput.Count -gt 0) { $branchOutput[0].Trim() } else { 'unknown' }
    if ($branchExit -ne 0) {
        throw "Default runtime link source is inside git, but the current branch could not be determined. Use the main worktree or set AI_PROJECT_DISCOVERY_ALLOW_NON_MAIN_SOURCE=1 for an explicit test/exception."
    }
    if ($branch -ne 'main') {
        throw "Default runtime link source must be the primary checkout of branch main (current: $branch). Use the main worktree, choose copy installation for fixed versions, or set AI_PROJECT_DISCOVERY_ALLOW_NON_MAIN_SOURCE=1 for an explicit test/exception."
    }
}

Assert-MainLinkSource

$defaultRoots = @(
    "$env:USERPROFILE\.agents\skills",
    "$env:APPDATA\devin\skills",
    "$env:USERPROFILE\.codex\skills",
    "$env:USERPROFILE\.claude\skills"
)
$roots = if ($TargetRoot.Count -gt 0) { $TargetRoot } else { $defaultRoots }
$targets = @($roots | ForEach-Object { Join-Path $_ $skillName })

function Remove-DirectoryLink {
    param([Parameter(Mandatory = $true)][string]$Path)
    if ($env:OS -eq 'Windows_NT') {
        cmd /c rmdir "$Path" | Out-Null
    } else {
        Remove-Item -LiteralPath $Path -Force
    }
}

function Test-SameLinkTarget {
    param(
        [Parameter(Mandatory = $true)]$Item,
        [Parameter(Mandatory = $true)][string]$Expected
    )
    $actual = $Item.Target
    if ($actual -is [array]) { $actual = $actual[0] }
    if (-not $actual) { return $false }
    try {
        return [string]::Equals((Resolve-Path $actual).Path.TrimEnd('\', '/'), (Resolve-Path $Expected).Path.TrimEnd('\', '/'), [System.StringComparison]::OrdinalIgnoreCase)
    } catch {
        return $false
    }
}

foreach ($target in $targets) {
    $parent = Split-Path -Parent $target

    if ($Uninstall) {
        if (-not (Test-Path $target)) { Write-Output "absent: $target"; continue }
        $item = Get-Item $target -Force
        if ($item.LinkType) {
            if ($PSCmdlet.ShouldProcess($target, 'remove skill link')) {
                Remove-DirectoryLink -Path $target
                Write-Output "removed link: $target"
            }
        } elseif ($Force -and (Test-Path (Join-Path $target 'SKILL.md'))) {
            Write-Warning "Removing copied skill directory because -Force was specified: $target"
            if ($PSCmdlet.ShouldProcess($target, 'remove copied skill directory')) {
                Remove-Item -LiteralPath $target -Recurse -Force
                Write-Output "removed copy: $target"
            }
        } else {
            Write-Warning "Skipping non-link directory (use -Uninstall -Force to remove an old copy): $target"
        }
        continue
    }

    if (-not (Test-Path $parent)) {
        New-Item -ItemType Directory -Path $parent -Force | Out-Null
    }

    if (Test-Path $target) {
        $item = Get-Item $target -Force
        if ($item.LinkType) {
            if (Test-SameLinkTarget -Item $item -Expected $skillSrc) {
                Write-Output "already linked: $target -> $skillSrc"
                continue
            }
            if (-not $Force) {
                Write-Warning "Existing link points elsewhere, skipping (use -Force to rebuild): $target"
                continue
            }
            if ($PSCmdlet.ShouldProcess($target, 'replace incorrect skill link')) {
                Remove-DirectoryLink -Path $target
            }
        } elseif (Test-Path (Join-Path $target 'SKILL.md')) {
            if (-not $Force) {
                Write-Warning "Existing copied skill is not a link, skipping (use -Force to replace with a link): $target"
                continue
            }
            Write-Warning "Replacing copied skill with a link because -Force was specified: $target"
            if ($PSCmdlet.ShouldProcess($target, 'replace copied skill with link')) {
                Remove-Item -LiteralPath $target -Recurse -Force
            }
        } else {
            Write-Warning "Existing non-skill directory, skipping: $target"
            continue
        }
    }

    if ($PSCmdlet.ShouldProcess($target, "link to $skillSrc")) {
        if ($env:OS -eq 'Windows_NT') {
            New-Item -ItemType Junction -Path $target -Target $skillSrc | Out-Null
            Write-Output "junction: $target -> $skillSrc"
        } else {
            New-Item -ItemType SymbolicLink -Path $target -Target $skillSrc | Out-Null
            Write-Output "symlink: $target -> $skillSrc"
        }
    }
}

if ($Uninstall) { Write-Output 'uninstall done.' } else { Write-Output 'install done.' }
