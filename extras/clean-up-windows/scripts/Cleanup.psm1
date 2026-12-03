#Requires -Version 5.1
Set-StrictMode -Version Latest

function Get-AiosAutomationKind {
    param([string]$Name, [string]$CommandLine)
    if ([string]::IsNullOrWhiteSpace($CommandLine)) { return '' }
    if ($Name -match '^(chromedriver|geckodriver|msedgedriver|operadriver)\.exe$') { return 'webdriver' }
    if ($Name -match '^(chrome|chromium|msedge|firefox|headless_shell)\.exe$' -and
        $CommandLine -match '(?i)(^|[\s"''])--?headless(=(new|old))?([\s"'']|$)') { return 'headless-browser' }
    if ($Name -eq 'node.exe' -and $CommandLine -match '(?i)[\\/](playwright|puppeteer)([\\/.-]|$)') { return 'browser-automation' }
    return ''
}

function Get-AiosCleanupToken {
    param($Row)
    # Bind consent to the exact snapshot, not only to a reusable numeric PID.
    $identity=@($Row.ProcessId,$Row.ParentProcessId,$Row.CreatedTicks,$Row.Name,
                $Row.CommandLine,$Row.ExecutablePath,$Row.OwnerSid,$Row.SessionId) | ConvertTo-Json -Compress
    $sha=[Security.Cryptography.SHA256]::Create()
    try { $digest=([BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($identity)))).Replace('-','').ToLowerInvariant() }
    finally { $sha.Dispose() }
    return ('{0}:{1}' -f $Row.ProcessId,$digest)
}

function Select-AiosCleanupCandidate {
    param([object[]]$Rows, [string]$CurrentSid, [int]$CurrentSession,
          [int]$SelfId, [long]$NowTicks=[DateTime]::UtcNow.Ticks)
    $byId=@{}; foreach ($row in $Rows) { $byId[[int]$row.ProcessId]=$row }
    $ancestors=@{}; $ancestor=$SelfId
    while ($ancestor -gt 0 -and -not $ancestors.ContainsKey($ancestor)) {
        $ancestors[$ancestor]=$true
        if (-not $byId.ContainsKey($ancestor)) { break }
        $ancestor=[int]$byId[$ancestor].ParentProcessId
    }
    foreach ($row in $Rows) {
        $number=[int]$row.ProcessId
        if ($number -le 4 -or $ancestors.ContainsKey($number)) { continue }
        if (-not $CurrentSid -or $row.OwnerSid -cne $CurrentSid -or $row.SessionId -ne $CurrentSession) { continue }
        if ($row.CreatedTicks -le 0 -or $row.CreatedTicks -gt ($NowTicks-[TimeSpan]::TicksPerMinute)) { continue }
        if ([string]::IsNullOrWhiteSpace($row.ExecutablePath)) { continue }
        $kind=Get-AiosAutomationKind $row.Name $row.CommandLine
        if (-not $kind) { continue }
        if ($byId.ContainsKey([int]$row.ParentProcessId)) {
            $parent=$byId[[int]$row.ParentProcessId]
            # Unknown/live parent is excluded. A newer PID owner is not the parent.
            if ($parent.CreatedTicks -le 0 -or $parent.CreatedTicks -le $row.CreatedTicks) { continue }
        }
        [pscustomobject]@{ ProcessId=$number; ParentProcessId=$row.ParentProcessId; Name=$row.Name;
            CreatedTicks=$row.CreatedTicks; WorkingSetMiB=[math]::Round($row.WorkingSetBytes/1MB,1);
            Kind=$kind; Token=(Get-AiosCleanupToken $row) }
    }
}

function Get-AiosOwnerSid {
    param($Process)
    try {
        # GetOwnerSid is read-only. Inherited WhatIf must not suppress identity
        # inspection; the separate stop operation still respects ShouldProcess.
        $result=Invoke-CimMethod -InputObject $Process -MethodName GetOwnerSid -ErrorAction Stop -WhatIf:$false -Confirm:$false
        if ($result.ReturnValue -eq 0) { return [string]$result.Sid }
    } catch { }  # No elevation or guess when ownership is unavailable.
    return ''
}

function Get-AiosWindowsSnapshot {
    if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) { throw 'This cleanup helper requires Windows.' }
    $currentSid=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    $currentSession=[Diagnostics.Process]::GetCurrentProcess().SessionId
    $rows=@(foreach ($process in (Get-CimInstance -ClassName Win32_Process -ErrorAction Stop)) {
        $owner=''; $ticks=0
        if ($null -ne $process.CreationDate) { $ticks=([DateTime]$process.CreationDate).ToUniversalTime().Ticks }
        if (Get-AiosAutomationKind $process.Name $process.CommandLine) {
            $owner=Get-AiosOwnerSid $process
        }
        [pscustomobject]@{ ProcessId=[int]$process.ProcessId; ParentProcessId=[int]$process.ParentProcessId;
            Name=[string]$process.Name; CommandLine=[string]$process.CommandLine; ExecutablePath=[string]$process.ExecutablePath;
            CreatedTicks=$ticks; OwnerSid=$owner; SessionId=[int]$process.SessionId; WorkingSetBytes=[long]$process.WorkingSetSize }
    })
    [pscustomobject]@{ Rows=$rows; CurrentSid=$currentSid; CurrentSession=$currentSession; SelfId=$PID }
}

function Get-AiosCleanupCandidate {
    $snapshot=Get-AiosWindowsSnapshot
    Select-AiosCleanupCandidate -Rows $snapshot.Rows -CurrentSid $snapshot.CurrentSid -CurrentSession $snapshot.CurrentSession -SelfId $snapshot.SelfId
}

function Invoke-AiosCleanup {
    [CmdletBinding(SupportsShouldProcess=$true,ConfirmImpact='High')]
    param([switch]$Apply, [string[]]$Token=@())
    $candidates=@(Get-AiosCleanupCandidate)
    if (-not $Apply) {
        # Display no command arguments, environment values or private paths.
        $candidates | Select-Object ProcessId,Name,WorkingSetMiB,Kind,Token
        Write-Host 'Preview only. Review the candidates. Apply requires selected tokens and confirmation.'
        return
    }
    if ($Token.Count -eq 0 -or @($Token | Where-Object { $_ -notmatch '^\d+:[a-f0-9]{64}$' }).Count -gt 0) {
        throw 'Apply requires exact Token values from the reviewed preview. No process was stopped.'
    }
    $selected=@($candidates | Where-Object { $Token -ccontains $_.Token })
    if (@($Token | Select-Object -Unique).Count -ne $selected.Count) { throw 'A selected candidate changed or disappeared. Preview again; nothing was stopped.' }
    foreach ($candidate in $selected) {
        if (-not $PSCmdlet.ShouldProcess(($candidate.Name+' PID '+$candidate.ProcessId),'Stop reviewed orphaned automation')) { continue }
        $held=$null
        try {
            # Hold the process object/handle while rechecking creation and ownership.
            $held=Get-Process -Id $candidate.ProcessId -ErrorAction Stop
            $null=$held.Handle
            if ([math]::Abs($held.StartTime.ToUniversalTime().Ticks-$candidate.CreatedTicks) -gt [TimeSpan]::TicksPerMillisecond) {
                Write-Warning 'Skipped a process whose creation time changed.'; continue
            }
            $fresh=@(Get-AiosCleanupCandidate | Where-Object { $_.Token -ceq $candidate.Token })
            if ($fresh.Count -ne 1) { Write-Warning 'Skipped a changed candidate. Preview again.'; continue }
            Stop-Process -InputObject $held -ErrorAction Stop -Confirm:$false
            Write-Host ('Stopped reviewed PID '+$candidate.ProcessId+'.')
        } catch { Write-Warning ('Skipped PID '+$candidate.ProcessId+': no longer available or access denied.') }
        finally { if ($null -ne $held) { $held.Dispose() } }
    }
}

Export-ModuleMember -Function Get-AiosAutomationKind,Get-AiosCleanupToken,Select-AiosCleanupCandidate,Get-AiosCleanupCandidate,Invoke-AiosCleanup
