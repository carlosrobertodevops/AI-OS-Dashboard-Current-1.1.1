#Requires -Version 5.1
[CmdletBinding()]
param()
$ErrorActionPreference='Stop'
if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) { throw 'This health helper requires Windows.' }
$system=Get-CimInstance -ClassName Win32_OperatingSystem -ErrorAction Stop
[pscustomobject]@{ TotalMemoryGiB=[math]::Round($system.TotalVisibleMemorySize/1MB,1);
    FreeMemoryGiB=[math]::Round($system.FreePhysicalMemory/1MB,1);
    UptimeHours=[math]::Round(((Get-Date)-$system.LastBootUpTime).TotalHours,1) } | Format-List
Write-Host 'Largest visible processes (names and memory only). This command stops nothing.'
Get-Process -ErrorAction SilentlyContinue | Sort-Object WorkingSet64 -Descending | Select-Object -First 10 Id,ProcessName,
    @{Name='WorkingSetMiB';Expression={[math]::Round($_.WorkingSet64/1MB,1)}} | Format-Table -AutoSize
