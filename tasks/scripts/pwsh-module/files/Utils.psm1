function ConvertTo-Slug {
    param([string]$Text)
    $s = $Text.ToLower()
    $s = $s -replace ' ', '-'
    return $s
}

Export-ModuleMember -Function ConvertTo-Slug
