$ErrorActionPreference = 'Stop'
$taskSource = 'D:\GAMES\ChumBell\ChumBell'
$taskStamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$taskDestination = "D:\GAMES\ChumBell\Backups\FullProject_$taskStamp"
New-Item -ItemType Directory -Path $taskDestination | Out-Null
$taskExcludes = @('DerivedDataCache','Intermediate','Saved','Backups','.git','.codex','.cursor','.gemini','.vscode','.codex-finalizer')
& robocopy $taskSource $taskDestination /E /COPY:DAT /DCOPY:DAT /R:1 /W:1 /XJ /XD $taskExcludes /NFL /NDL /NJH /NJS /NP
if ($LASTEXITCODE -ge 8) { throw "Backup copy failed: $LASTEXITCODE" }
$taskManifest = foreach ($taskFile in Get-ChildItem -LiteralPath $taskDestination -File -Recurse) {
    $taskRelative = $taskFile.FullName.Substring($taskDestination.Length + 1)
    $taskOriginal = Join-Path $taskSource $taskRelative
    $taskSourceHash = (Get-FileHash -LiteralPath $taskOriginal -Algorithm SHA256).Hash
    $taskCopyHash = (Get-FileHash -LiteralPath $taskFile.FullName -Algorithm SHA256).Hash
    if ($taskSourceHash -ne $taskCopyHash) { throw "Hash mismatch: $taskRelative" }
    [PSCustomObject]@{ Path=$taskRelative; Bytes=$taskFile.Length; SHA256=$taskCopyHash }
}
$taskManifest | Export-Csv -LiteralPath (Join-Path $taskDestination 'BACKUP_SHA256.csv') -NoTypeInformation -Encoding UTF8
[PSCustomObject]@{ Backup=$taskDestination; Files=$taskManifest.Count; Bytes=($taskManifest | Measure-Object Bytes -Sum).Sum; Verified=$true } | ConvertTo-Json
