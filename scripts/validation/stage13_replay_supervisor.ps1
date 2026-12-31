[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$RunId,
    [string]$RunnerPath = (Join-Path $PSScriptRoot 'a23_stage13_portfolio_replay_runner.py'),
    [string]$OutputDirectory = '',
    [int]$IntervalSeconds = 15,
    [int]$StallSeconds = 180,
    [int]$MemoryLimitMB = 4096,
    [int]$MaxRestarts = 5,
    [int]$StopAfterBatches = 0
)
$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
if ([string]::IsNullOrWhiteSpace($OutputDirectory)) {
    $OutputDirectory = Join-Path $repoRoot ('reports\validation\' + $RunId.Replace('-', '_'))
}
if (-not [System.IO.Path]::IsPathRooted($OutputDirectory)) {
    $OutputDirectory = Join-Path $repoRoot $OutputDirectory
}
$OutputDirectory = [System.IO.Path]::GetFullPath($OutputDirectory)
New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
$progressPath = Join-Path $OutputDirectory 'progress.json'
$checkpointPath = Join-Path $OutputDirectory 'portfolio_runtime_checkpoints.sqlite3'
$historyPath = Join-Path $OutputDirectory 'supervisor.jsonl'
$lockPath = Join-Path $OutputDirectory 'supervisor.lock'
$checkpointCountScript = Join-Path $PSScriptRoot 'stage13_checkpoint_count.py'
$durableStorePaths = @(
    (Join-Path $OutputDirectory 'track6_state'),
    (Join-Path $OutputDirectory 'track6_outbox'),
    (Join-Path $OutputDirectory 's9_validation_state.sqlite3'),
    $checkpointPath
)
$pythonExe = (& py -c 'import sys; print(sys.executable)').Trim()
if (-not (Test-Path -LiteralPath $pythonExe) -or -not (Test-Path -LiteralPath $RunnerPath)) {
    throw 'STAGE13_SUPERVISOR_RUNNER_OR_PYTHON_MISSING'
}
$lock = $null
try {
    $lock = [System.IO.File]::Open($lockPath, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
} catch {
    throw 'STAGE13_SUPERVISOR_ALREADY_RUNNING_OR_LOCKED'
}
function Get-CheckpointCount {
    if (-not (Test-Path -LiteralPath $checkpointPath)) { return 0 }
    $count = & $pythonExe $checkpointCountScript $checkpointPath
    if ($LASTEXITCODE -ne 0) { return 0 }
    return [int]($count | Select-Object -Last 1)
}
function Get-StoreSignature([string[]]$Paths) {
    $records = @()
    foreach ($path in $Paths) {
        if (-not (Test-Path -LiteralPath $path)) { continue }
        $item = Get-Item -LiteralPath $path -Force
        $files = if ($item.PSIsContainer) {
            @(Get-ChildItem -LiteralPath $path -File -Recurse -Force | Sort-Object FullName)
        } else { @($item) }
        foreach ($file in $files) {
            $records += ('{0}|{1}|{2}' -f $file.FullName, [long]$file.Length, [long]$file.LastWriteTimeUtc.Ticks)
        }
    }
    $canonical = $records -join [Environment]::NewLine
    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    try {
        $sha = $algorithm.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($canonical))
    } finally {
        $algorithm.Dispose()
    }
    return [System.BitConverter]::ToString($sha).Replace('-', '').ToLowerInvariant()
}
function Write-JsonAtomic([string]$Path, [object]$Value) {
    $temporary = "$Path.tmp"
    $json = $Value | ConvertTo-Json -Depth 8 -Compress
    [System.IO.File]::WriteAllText($temporary, $json, [System.Text.UTF8Encoding]::new($false))
    Move-Item -LiteralPath $temporary -Destination $Path -Force
}
function Write-SupervisorRecord([hashtable]$Record) {
    Add-Content -LiteralPath $historyPath -Value ($Record | ConvertTo-Json -Depth 8 -Compress) -Encoding utf8
}
$env:A23_STAGE13_RUN_ID = $RunId
$env:A23_STAGE13_OUTPUT_DIRECTORY = $OutputDirectory
$env:A23_STAGE13_STOP_AFTER_BATCHES = [string]$StopAfterBatches
$env:A23_STAGE13_CHECKPOINT_INTERVAL = '250'
$attempt = 0
$finalStatus = 'NOT_STARTED'
try {
    while ($attempt -le $MaxRestarts) {
        $attempt++
        $attemptStartedUtc = [DateTime]::UtcNow
        $stdoutPath = Join-Path $OutputDirectory ('runner_attempt_{0:D2}.stdout.log' -f $attempt)
        $stderrPath = Join-Path $OutputDirectory ('runner_attempt_{0:D2}.stderr.log' -f $attempt)
        $watchdogPath = Join-Path $OutputDirectory ('watchdog_attempt_{0:D2}.json' -f $attempt)
        $watchdogHistoryPath = "$watchdogPath.jsonl"
        $process = Start-Process -FilePath $pythonExe -ArgumentList @($RunnerPath) -WorkingDirectory $repoRoot -PassThru -NoNewWindow -RedirectStandardOutput $stdoutPath -RedirectStandardError $stderrPath
        $lastCpu = [double]$process.CPU
        $lastProgressBatch = -1
        $lastProgressWriteUtc = [DateTime]::MinValue
        $lastStoreSignature = Get-StoreSignature $durableStorePaths
        $lastActivityUtc = [DateTime]::UtcNow
        $restartReason = ''
        while ($true) {
            $process.Refresh()
            if ($process.HasExited) {
                Write-JsonAtomic $watchdogPath @{
                    status='PROCESS_EXITED'; process_id=$process.Id; progress_batch=$lastProgressBatch
                    cpu_seconds=$process.CPU; working_set_mb=[math]::Round($process.WorkingSet64/1MB,1)
                    private_memory_mb=[math]::Round($process.PrivateMemorySize64/1MB,1)
                    checkpoint_available=((Get-CheckpointCount) -gt 0); observed_at=[DateTimeOffset]::Now.ToString('o')
                }
                break
            }
            $progress = $null
            $progressWriteUtc = [DateTime]::MinValue
            if (Test-Path -LiteralPath $progressPath) {
                try {
                    $progressItem = Get-Item -LiteralPath $progressPath
                    $progressWriteUtc = $progressItem.LastWriteTimeUtc
                    $progress = Get-Content -LiteralPath $progressPath -Raw | ConvertFrom-Json
                } catch {}
            }
            $progressBatch = if ($null -ne $progress -and $null -ne $progress.batches) { [int]$progress.batches } else { -1 }
            $cpu = [double]$process.CPU
            $storeSignature = Get-StoreSignature $durableStorePaths
            $progressAdvanced = $progressBatch -gt $lastProgressBatch
            $heartbeatChanged = $progressWriteUtc -gt $lastProgressWriteUtc
            $storeChanged = $storeSignature -ne $lastStoreSignature
            $cpuChanged = $cpu -gt ($lastCpu + 0.01)
            $activityChanged = $progressAdvanced -or $heartbeatChanged -or $storeChanged -or $cpuChanged
            if ($activityChanged) { $lastActivityUtc = [DateTime]::UtcNow }
            $stalledSeconds = [math]::Round(([DateTime]::UtcNow - $lastActivityUtc).TotalSeconds, 1)
            $status = if ($progressAdvanced) { 'PROGRESS_ADVANCED' } elseif ($heartbeatChanged) { 'HEARTBEAT_UPDATED' } elseif ($storeChanged) { 'DURABLE_STORE_UPDATED' } elseif ($cpuChanged) { 'BUSY_NO_PROGRESS' } elseif ($stalledSeconds -ge $StallSeconds) { 'STALLED' } else { 'MONITORING' }
            $workingSetMB = [math]::Round($process.WorkingSet64 / 1MB, 1)
            $privateMemoryMB = [math]::Round($process.PrivateMemorySize64 / 1MB, 1)
            if ($privateMemoryMB -ge $MemoryLimitMB) {
                $status = if ($activityChanged) { 'MEMORY_PRESSURE_ACTIVE' } else { 'MEMORY_PRESSURE' }
            }
            $observation = @{
                status=$status; process_id=$process.Id; progress_batch=$progressBatch
                progress_status=if ($null -ne $progress) { $progress.status } else { $null }
                cpu_seconds=$cpu; working_set_mb=$workingSetMB; private_memory_mb=$privateMemoryMB
                stalled_seconds=$stalledSeconds; checkpoint_available=((Get-CheckpointCount) -gt 0)
                durable_store_signature=$storeSignature; observed_at=[DateTimeOffset]::Now.ToString('o')
            }
            Write-JsonAtomic $watchdogPath $observation
            Add-Content -LiteralPath $watchdogHistoryPath -Value ($observation | ConvertTo-Json -Depth 8 -Compress) -Encoding utf8
            if ($status -eq 'STALLED' -and (Get-CheckpointCount) -gt 0) {
                Stop-Process -Id $process.Id -Force
                $restartReason = 'WATCHDOG_STALLED_RESUME_FROM_LAST_CHECKPOINT'
                break
            }
            if ($status -in @('MEMORY_PRESSURE', 'MEMORY_PRESSURE_ACTIVE')) {
                $availableCheckpointCount = Get-CheckpointCount
                Stop-Process -Id $process.Id -Force
                $restartReason = if ($availableCheckpointCount -gt 0) {
                    'MEMORY_LIMIT_REACHED_RESUME_FROM_LAST_CHECKPOINT'
                } else {
                    'MEMORY_LIMIT_REACHED_WITHOUT_CHECKPOINT'
                }
                break
            }
            $lastCpu = $cpu
            $lastProgressBatch = $progressBatch
            $lastProgressWriteUtc = $progressWriteUtc
            $lastStoreSignature = $storeSignature
            Start-Sleep -Seconds ([Math]::Max(1, $IntervalSeconds))
        }
        $process.WaitForExit()
        $process.Refresh()
        $checkpointCount = Get-CheckpointCount
        $progress = $null
        $progressFresh = $false
        if (Test-Path -LiteralPath $progressPath) {
            try {
                $progressItem = Get-Item -LiteralPath $progressPath
                $progressFresh = $progressItem.LastWriteTimeUtc -ge $attemptStartedUtc.AddSeconds(-2)
                $progress = Get-Content -LiteralPath $progressPath -Raw | ConvertFrom-Json
            } catch {}
        }
        $finalStatus = if ($null -ne $progress -and $progressFresh) { [string]$progress.status } elseif ($null -ne $progress) { 'PROGRESS_STALE_FROM_PRIOR_ATTEMPT' } else { 'PROGRESS_UNAVAILABLE' }
        if ($finalStatus -notin @('REPLAY_COMPLETED','REPLAY_PAUSED_AT_CHECKPOINT') -and $checkpointCount -gt 0 -and [string]::IsNullOrWhiteSpace($restartReason)) {
            $restartReason = 'PROCESS_EXIT_WITH_VALID_CHECKPOINT'
        }
        $exitCode = $null
        try {
            if ($process.HasExited) { $exitCode = [int]$process.ExitCode }
        } catch {}
        Write-SupervisorRecord @{
            attempt=$attempt; process_id=$process.Id; exit_code=$exitCode
            progress_status=$finalStatus; batches=if ($null -ne $progress -and $progressFresh) { $progress.batches } else { $null }
            checkpoint_count=$checkpointCount; restart_reason=$restartReason
            observed_at=[DateTimeOffset]::Now.ToString('o')
        }
        if ($finalStatus -in @('REPLAY_COMPLETED','REPLAY_PAUSED_AT_CHECKPOINT')) { break }
        if ($checkpointCount -le 0 -or $attempt -gt $MaxRestarts) { break }
    }
} finally {
    if ($null -ne $lock) { $lock.Dispose() }
    Remove-Item -LiteralPath $lockPath -Force -ErrorAction SilentlyContinue
}
Write-Output ("STAGE13_SUPERVISOR_STATUS={0}; ATTEMPTS={1}; CHECKPOINTS={2}" -f $finalStatus,$attempt,(Get-CheckpointCount))
