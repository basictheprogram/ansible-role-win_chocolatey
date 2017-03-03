<# 
 .Synopsis
  Synopis.

 .Description
  Install chocolatey. See https://chocolatey.org/install for details.

 .Parameter ParameterOne
 ParameterOne.

 .Example
   # Example1.
   Example-One
#>

[CmdletBinding(SupportsShouldProcess=$true)]

try 
{
    if ($PSVersionTable.psversion.Major -ge 3)
    {
        Write-Verbose "Powershell 3+"
        $env:chocolateyUseWindowsCompression = 'false'
        iwr https://chocolatey.org/install.ps1 -UseBasicParsing | iex
        exit $LASTEXITCODE
    }
    else 
    {
        Write-Verbose "Powershell 3 or lower"
        iex ((New-Object System.Net.WebClient).DownloadString('https://chocolatey.org/install.ps1'))
        exit $LASTEXITCODE
    }
}
catch
{
    $ErrorMessage = $_.Exception.Message
    $FailedItem = $_.Exception.ItemName
    Write-Host "Error: $ErrorMessage"
    exit -1
}