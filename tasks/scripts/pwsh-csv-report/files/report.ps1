param(
    [string]$Path = "sales.csv"
)
$rows = Import-Csv $Path
$totals = @{}
foreach ($r in $rows) {
    if (-not $totals.ContainsKey($r.Region)) { $totals[$r.Region] = "" }
    $totals[$r.Region] += $r.Amount
}
$totals.GetEnumerator() | ForEach-Object { [pscustomobject]@{ Region = $_.Key; Total = $_.Value } } | ConvertTo-Json
