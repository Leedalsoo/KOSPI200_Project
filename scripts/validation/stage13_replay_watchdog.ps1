[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][int]$ProcessId,
    [Parameter(Mandatory = $true)][string]$ProgressPath,
    [string[]]$DurableStorePaths = @(),
    [string]$CheckpointPath = '',
    [string]$OutputPath = '',
    [int]$IntervalSeconds = 15,
    [int]$StallSeconds = 120,
    [int]$MemoryLimitMB = 4096,
    [switch]$Once
)

$ErrorActionPreference = 'Stop'
$progressFile = [System.IO.Path]::GetFullPath($ProgressPath)
if ([string]::IsNullOrWhiteSpace($OutputPath)) {
    $OutputPath = "$progressFile.watchdog.json"
}
$outputFile = [System.IO.Path]::GetFullPath($OutputPath)
$historyFile = "$outputFile.jsonl"
$checkpointAvailable = $false
if (-not [string]::IsNullOrWhiteSpace($CheckpointPath)) {
    $checkpointAvailable = Test-Path -LiteralPath $CheckpointPath
}
$lastBatch = $null
$lastProgressWrite = $null
$lastCpu = $null
$lastStoreSignature = $null
$lastActivityUtc = [DateTime]::UtcNow

function Get-StoreObservation([string[]]$Paths) {
    $items = @()
    foreach ($path in $Paths) {
        if (-not (Test-Path -LiteralPath $path)) { continue }
        $item = Get-Item -LiteralPath $path -Force
        if ($item.PSIsContainer) {
            $files = @(Get-ChildItem -LiteralPath $path -File -Recurse -Force | Where-Object { $_.Name -notlike '*.lock' } | Sort-Object FullName)
        } else {
            $files = @($item)
        }
        foreach ($file in $files) {
            $items += [pscustomobject]@{
                Path = $file.FullName
                Length = [long]$file.Length
                LastWriteUtcTicks = [long]$file.LastWriteTimeUtc.Ticks
            }
        }
    }
    $canonical = if ($items.Count -eq 0) { '[]' } else { ($items | ConvertTo-Json -Depth 4 -Compress) }
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($canonical)
    $shaAlgorithm = [System.Security.Cryptography.SHA256]::Create()
    try { $sha = [System.BitConverter]::ToString($shaAlgorithm.ComputeHash($bytes)).Replace('-', '').ToLowerInvariant() } finally { $shaAlgorithm.Dispose() }
    return [pscustomobject]@{ Signature = $sha; Files = $items }
}

function Write-WatchdogRecord($Record) {
    $directory = Split-Path -Parent $outputFile
    if ($directory) { New-Item -ItemType Directory -Force -Path $directory | Out-Null }
    $json = $Record | ConvertTo-Json -Depth 8
    $temporary = "$outputFile.tmp"
    [System.IO.File]::WriteAllText($temporary, $json, [System.Text.UTF8Encoding]::new($false))
    Move-Item -LiteralPath $temporary -Destination $outputFile -Force
    Add-Content -LiteralPath $historyFile -Value ($Record | ConvertTo-Json -Depth 8 -Compress) -Encoding utf8
}

while ($true) {
    $now = [DateTime]::UtcNow
    $proc = Get-Process -Id $ProcessId -ErrorAction SilentlyContinue
    if ($null -eq $proc) {
        $record = [pscustomobject]@{
            process_id = $ProcessId; observed_at_utc = $now.ToString('o'); status = 'PROCESS_EXITED'
            progress_batch = $lastBatch; cpu_seconds = $lastCpu; working_set_mb = $null; private_memory_mb = $null
            stalled_seconds = [math]::Round(($now - $lastActivityUtc).TotalSeconds, 1)
            checkpoint_available = $checkpointAvailable
            action = 'INSPECT_EXIT_CODE_AND_LAST_CHECKPOINT'
        }
        Write-WatchdogRecord $record
        break
    }

    $progress = $null
    $progressWrite = $null
    if (Test-Path -LiteralPath $progressFile) {
        $progressItem = Get-Item -LiteralPath $progressFile
        $progressWrite = [long]$progressItem.LastWriteTimeUtc.Ticks
        try { $progress = Get-Content -LiteralPath $progressFile -Raw | ConvertFrom-Json } catch { $progress = $null }
    }
    $batch = if ($null -ne $progress.batches) { [long]$progress.batches } elseif ($null -ne $progress.batch_index) { [long]$progress.batch_index } else { $null }
    $cpu = [double]$proc.CPU
    $workingSetMB = [math]::Round($proc.WorkingSet64 / 1MB, 1)
    $privateMemoryMB = [math]::Round($proc.PrivateMemorySize64 / 1MB, 1)
    $stores = Get-StoreObservation $DurableStorePaths

    $progressAdvanced = ($null -ne $batch -and $null -ne $lastBatch -and $batch -gt $lastBatch)
    $progressFileUpdated = ($null -ne $progressWrite -and $null -ne $lastProgressWrite -and $progressWrite -gt $lastProgressWrite)
    $cpuAdvanced = ($null -ne $lastCpu -and $cpu -gt ($lastCpu + 0.25))
    $storeAdvanced = ($null -ne $lastStoreSignature -and $stores.Signature -ne $lastStoreSignature)
    $activity = $progressAdvanced -or $progressFileUpdated -or $cpuAdvanced -or $storeAdvanced
    if ($activity) { $lastActivityUtc = $now }
    $stalledSeconds = [math]::Round(($now - $lastActivityUtc).TotalSeconds, 1)

    $activityStatus = if ($progressAdvanced) { 'PROGRESS_ADVANCED' } elseif ($progressFileUpdated) { 'HEARTBEAT_UPDATED' } elseif ($cpuAdvanced -or $storeAdvanced) { 'BUSY_NO_PROGRESS' } elseif ($null -eq $lastBatch) { 'MONITORING_INITIALIZED' } elseif ($stalledSeconds -ge $StallSeconds) { 'STALLED' } else { 'NO_PROGRESS_YET' }
    $status = $activityStatus
    if ($privateMemoryMB -ge $MemoryLimitMB) {
        $status = if ($activity) { 'MEMORY_PRESSURE_ACTIVE' } else { 'MEMORY_PRESSURE' }
    }
    $record = [pscustomobject]@{
        process_id = $ProcessId; observed_at_utc = $now.ToString('o'); status = $status
        activity_status = $activityStatus; progress_batch = $batch; progress_file_updated = $progressFileUpdated
        progress_total_batches = if ($null -ne $progress.total_batches) { $progress.total_batches } else { $null }
        cpu_seconds = [math]::Round($cpu, 2); working_set_mb = $workingSetMB; private_memory_mb = $privateMemoryMB
        durable_store_signature = $stores.Signature; durable_store_files = $stores.Files
        stalled_seconds = $stalledSeconds
        checkpoint_available = $checkpointAvailable
        action = if ($status -eq 'STALLED' -and $checkpointAvailable) { 'VERIFY_CHECKPOINT_THEN_RESUME' } elseif ($status -eq 'STALLED') { 'INVESTIGATE_BEFORE_RESTART' } elseif ($status -like 'MEMORY_PRESSURE*') { 'REDUCE_CACHE_OR_CHECKPOINT_SOON' } else { 'CONTINUE_MONITORING' }
    }
    Write-WatchdogRecord $record
    $lastBatch = $batch
    $lastProgressWrite = $progressWrite
    $lastCpu = $cpu
    $lastStoreSignature = $stores.Signature
    if ($Once) { break }
    Start-Sleep -Seconds ([math]::Max(1, $IntervalSeconds))
}



