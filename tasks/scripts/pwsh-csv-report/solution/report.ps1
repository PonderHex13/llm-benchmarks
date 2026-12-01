param(
    [Parameter(Mandatory)][string]$Path,
    [double]$MinTotal = 0
)
if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
    [Console]::Error.WriteLine("File not found: $Path")
    exit 1
}
$result = @(Import-Csv -LiteralPath $Path |
    Group-Object Region |
    ForEach-Object {
        [pscustomobject]@{
            Region = $_.Name
            Total  = [math]::Round(($_.Group | ForEach-Object { [double]$_.Amount } | Measure-Object -Sum).Sum, 2)
        }
    } |
    Where-Object { $_.Total -ge $MinTotal } |
    Sort-Object Total -Descending)
ConvertTo-Json -InputObject $result
