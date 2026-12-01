param(
    [string]$Environment = "staging",
    [switch]$Force
)
if ($Environment -notin @("staging", "production")) {
    [Console]::Error.WriteLine("error: unknown environment '$Environment'"); exit 2
}
if ($Environment -eq "production" -and -not $Force) {
    [Console]::Error.WriteLine("error: production deploy needs -Force"); exit 3
}
$cfg = @{ APP_NAME = ""; VERSION = ""; EXTRA_ARGS = "" }
foreach ($line in Get-Content -LiteralPath "deploy.env") {
    if ($line -eq "" -or $line.StartsWith("#")) { continue }
    $i = $line.IndexOf("=")
    if ($i -lt 0) { $key = $line; $value = $line } else { $key = $line.Substring(0, $i); $value = $line.Substring($i + 1) }
    if ($cfg.ContainsKey($key)) { $cfg[$key] = $value }
}
if (-not $cfg.APP_NAME -or -not $cfg.VERSION) {
    [Console]::Error.WriteLine("error: APP_NAME and VERSION must be set in deploy.env"); exit 4
}
Write-Output "Deploying $($cfg.APP_NAME) v$($cfg.VERSION) to $Environment"
[ordered]@{ app = $cfg.APP_NAME; version = $cfg.VERSION; environment = $Environment; extraArgs = $cfg.EXTRA_ARGS } |
    ConvertTo-Json -Compress | Set-Content -LiteralPath "manifest.json"
