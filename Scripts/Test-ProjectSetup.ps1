param([string]$EngineRoot = '')

# Read-only checks; independent of the checkout drive/directory.
$ErrorActionPreference = 'Stop'
$taskProjectRoot = Split-Path $PSScriptRoot -Parent
$script:FailureCount = 0
function Report([bool]$Ok, [string]$Message) {
    if ($Ok) { Write-Host "[OK] $Message" -ForegroundColor Green }
    else { $script:FailureCount++; Write-Host "[FAIL] $Message" -ForegroundColor Red }
}
function Read-Descriptor([string]$Path) {
    # UE accepts comments/trailing commas in some engine .uplugin files;
    # Windows PowerShell's JSON reader does not. Preserve quoted strings.
    $text = Get-Content -LiteralPath $Path -Raw
    $text = [regex]::Replace($text, '"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/', {
        param($match)
        if ($match.Value.StartsWith('"')) { $match.Value } else { '' }
    })
    $text = [regex]::Replace($text, '"(?:\\.|[^"\\])*"|,(?=\s*[}\]])', {
        param($match)
        if ($match.Value -eq ',') { '' } else { $match.Value }
    })
    return ($text | ConvertFrom-Json)
}

Push-Location $taskProjectRoot
try {
    Report (Test-Path -LiteralPath 'ChumBell.uproject') 'Project descriptor exists'
    $project = Get-Content -LiteralPath 'ChumBell.uproject' -Raw | ConvertFrom-Json
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
        Report $false 'Git is missing; install Git and Git LFS'
    } else {
        $null = & git lfs version 2>&1
        Report ($LASTEXITCODE -eq 0) 'Git LFS is installed'
        if ($LASTEXITCODE -eq 0) {
            $lfsFiles = @(& git lfs ls-files -n)
            $bad = @()
            foreach ($name in $lfsFiles) {
                $path = Join-Path $taskProjectRoot $name
                if (-not (Test-Path -LiteralPath $path)) { $bad += $name; continue }
                $stream = [IO.File]::OpenRead($path)
                try {
                    $buffer = New-Object byte[] 64
                    $count = $stream.Read($buffer, 0, $buffer.Length)
                    $prefix = [Text.Encoding]::ASCII.GetString($buffer, 0, $count)
                    if ($prefix.StartsWith('version https://git-lfs.github.com/spec/v1')) { $bad += $name }
                } finally { $stream.Dispose() }
            }
            Report ($lfsFiles.Count -gt 0 -and $bad.Count -eq 0) "LFS assets downloaded ($($lfsFiles.Count) files; missing/pointers: $($bad.Count))"
            $bad | Select-Object -First 5 | ForEach-Object { Write-Host "  $_" }
        }
        $submodule = @(& git submodule status --recursive)
        Report ($LASTEXITCODE -eq 0 -and $submodule.Count -gt 0 -and @($submodule | Where-Object { $_ -match '^[-+U]' }).Count -eq 0) 'Submodules match pinned commits'
    }
    Report (Test-Path -LiteralPath 'Plugins/VibeUE/Source/VibeUE/VibeUE.Build.cs') 'VibeUE source is present'
    foreach ($map in @('L_Sewer_Junction02','L_Sewer_Greybox','L_Level01_BellCourtyard')) {
        Report (Test-Path -LiteralPath "Content/Maps/$map.umap") "Map present: $map"
    }
    if ($EngineRoot) {
        $versionFile = Join-Path $EngineRoot 'Engine/Build/Build.version'
        Report (Test-Path -LiteralPath $versionFile) 'Engine installation exists'
        if (Test-Path -LiteralPath $versionFile) {
            $version = Get-Content -LiteralPath $versionFile -Raw | ConvertFrom-Json
            Report ($version.MajorVersion -eq 5 -and $version.MinorVersion -eq 8 -and $version.PatchVersion -eq 2) "Engine version $($version.MajorVersion).$($version.MinorVersion).$($version.PatchVersion); reference environment is 5.8.2"
            $available = @{}
            foreach ($root in @((Join-Path $EngineRoot 'Engine/Plugins'),(Join-Path $taskProjectRoot 'Plugins'))) {
                Get-ChildItem -LiteralPath $root -Recurse -Filter '*.uplugin' -File | ForEach-Object { $available[$_.BaseName] = $_.FullName }
            }
            $queue = New-Object 'System.Collections.Generic.Queue[string]'
            foreach ($plugin in $project.Plugins) { if ($plugin.Enabled -eq $true) { $queue.Enqueue($plugin.Name) } }
            $seen = @{}
            while ($queue.Count -gt 0) {
                $name = $queue.Dequeue()
                if ($seen.ContainsKey($name)) { continue }; $seen[$name] = $true
                Report ($available.ContainsKey($name)) "Required plugin: $name"
                if ($available.ContainsKey($name)) {
                    $descriptor = Read-Descriptor $available[$name]
                    foreach ($dependency in $descriptor.Plugins) {
                        if ($dependency.Enabled -eq $true -and $dependency.Optional -ne $true) { $queue.Enqueue($dependency.Name) }
                    }
                }
            }
        }
    } else {
        Write-Host '[NOTE] Engine/plugin checks skipped. Pass -EngineRoot pointing to UE_5.8.' -ForegroundColor Yellow
    }
    Write-Host 'This checks saved files and dependencies, not Blueprint compilation or a playable build.'
} finally { Pop-Location }
if ($script:FailureCount -gt 0) { exit 1 }
exit 0
