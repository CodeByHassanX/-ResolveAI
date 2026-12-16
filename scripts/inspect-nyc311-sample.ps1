#Requires -Version 7.5
# Download a small genuine sample; this does not evaluate agency performance.
param([switch]$Refresh)

$ErrorActionPreference = 'Stop'
$sampleDirectory = Join-Path (Split-Path $PSScriptRoot -Parent) 'data/samples/nyc311_dot_pothole_2025_01'
if ((Test-Path -LiteralPath $sampleDirectory) -and -not $Refresh) {
    throw 'The local sample already exists. Inspect it without downloading again, or use -Refresh to explicitly replace it.'
}
$sampleFields = @('unique_key', 'created_date', 'closed_date', 'agency', 'complaint_type', 'descriptor', 'status', 'resolution_description')
$sampleQuery = [ordered]@{
    '$select' = $sampleFields -join ','
    '$where' = "agency = 'DOT' AND complaint_type = 'Street Condition' AND descriptor = 'Pothole' AND created_date >= '2025-01-01T00:00:00' AND created_date < '2025-02-01T00:00:00'"
    '$order' = 'created_date ASC, unique_key ASC'
    '$limit' = '20'
}
$sampleQueryText = ($sampleQuery.GetEnumerator() | ForEach-Object {
    [uri]::EscapeDataString($_.Key) + '=' + [uri]::EscapeDataString($_.Value)
}) -join '&'
$sampleUrl = 'https://data.cityofnewyork.us/resource/erm2-nwe9.json?' + $sampleQueryText
$sampleResponse = Invoke-WebRequest -Uri $sampleUrl -UseBasicParsing -TimeoutSec 30
$sampleRetrievedAt = [DateTime]::UtcNow.ToString('o')
$sampleRows = @($sampleResponse.Content | ConvertFrom-Json -DateKind String)
if ($sampleRows.Count -eq 0 -or $sampleRows.Count -gt 20) {
    throw 'Unexpected row count. Inspect the query; never invent replacement records.'
}
foreach ($sampleRow in $sampleRows) {
    if ($sampleRow.agency -ne 'DOT' -or $sampleRow.complaint_type -ne 'Street Condition' -or $sampleRow.descriptor -ne 'Pothole') {
        throw 'A returned record does not match the requested category.'
    }
    $sampleCreatedAt = [DateTime]::MinValue
    if ([string]::IsNullOrWhiteSpace($sampleRow.unique_key) -or
        -not [DateTime]::TryParse($sampleRow.created_date, [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::None, [ref]$sampleCreatedAt) -or
        $sampleCreatedAt -lt [DateTime]'2025-01-01' -or $sampleCreatedAt -ge [DateTime]'2025-02-01') {
        throw 'A returned record has a missing identifier or an invalid/out-of-window creation date.'
    }
}
if (@($sampleRows | Group-Object unique_key | Where-Object Count -gt 1).Count -gt 0) {
    throw 'Repeated request identifiers returned; inspect the response before saving.'
}
New-Item -ItemType Directory -Path $sampleDirectory -Force | Out-Null
$sampleJsonPath = Join-Path $sampleDirectory 'sample.json'
[System.IO.File]::WriteAllText($sampleJsonPath, $sampleResponse.Content, [System.Text.UTF8Encoding]::new($false))
$sampleRows | Select-Object -Property $sampleFields | Export-Csv -LiteralPath (Join-Path $sampleDirectory 'sample.csv') -NoTypeInformation -Encoding utf8
$sampleProvenance = [ordered]@{
    source_url = $sampleUrl
    retrieved_at_utc = $sampleRetrievedAt
    sha256_saved_json = (Get-FileHash -LiteralPath $sampleJsonPath -Algorithm SHA256).Hash
    query = $sampleQuery
    row_count = $sampleRows.Count
    selection = 'Earliest 20 matching records; not random or representative; no status filter.'
    caution = 'Source is mutable. CSV blanks may reflect missing API fields, not confirmed open status.'
}
$sampleProvenance | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $sampleDirectory 'provenance.json') -Encoding utf8
Write-Output "Saved $($sampleRows.Count) genuine records to $sampleDirectory"
$sampleRows | Group-Object status | Select-Object Name, Count | Format-Table
Write-Output 'First five records:'
$sampleRows | Select-Object -First 5 unique_key, created_date, closed_date, status | Format-Table -AutoSize
Write-Output 'Inspect resolution_description in sample.json before interpreting closure.'
