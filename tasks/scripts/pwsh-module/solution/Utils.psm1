function ConvertTo-Slug {
    param([string]$Text)
    $norm = $Text.Normalize([Text.NormalizationForm]::FormD)
    $sb = [Text.StringBuilder]::new()
    foreach ($c in $norm.ToCharArray()) {
        if ([Globalization.CharUnicodeInfo]::GetUnicodeCategory($c) -ne [Globalization.UnicodeCategory]::NonSpacingMark) {
            [void]$sb.Append($c)
        }
    }
    $s = $sb.ToString().ToLowerInvariant()
    $s = $s -replace '[^a-z0-9]+', '-'
    return $s.Trim('-')
}

function Get-LargeFiles {
    param(
        [Parameter(Mandatory)][string]$Path,
        [ValidateRange(0, 100000)][double]$MinSizeMB = 10,
        [int]$Top = 5
    )
    Get-ChildItem -LiteralPath $Path -Recurse -File |
        Where-Object { $_.Length -ge $MinSizeMB * 1MB } |
        Sort-Object Length -Descending |
        Select-Object -First $Top |
        ForEach-Object {
            [pscustomobject]@{ Name = $_.Name; FullName = $_.FullName; SizeMB = [math]::Round($_.Length / 1MB, 1) }
        }
}

Export-ModuleMember -Function ConvertTo-Slug, Get-LargeFiles
