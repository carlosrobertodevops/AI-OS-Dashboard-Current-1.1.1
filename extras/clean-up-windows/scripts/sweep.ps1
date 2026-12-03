#Requires -Version 5.1
[CmdletBinding(SupportsShouldProcess=$true,ConfirmImpact='High')]
param([switch]$Apply,[string[]]$Token=@())
$ErrorActionPreference='Stop'
Import-Module (Join-Path $PSScriptRoot 'Cleanup.psm1') -Force
# Confirmation/WhatIf propagate to the command that actually performs the action.
$options=@{Apply=$Apply;Token=$Token}
if ($PSBoundParameters.ContainsKey('Confirm')) { $options.Confirm=$PSBoundParameters['Confirm'] }
if ($PSBoundParameters.ContainsKey('WhatIf')) { $options.WhatIf=$PSBoundParameters['WhatIf'] }
Invoke-AiosCleanup @options
