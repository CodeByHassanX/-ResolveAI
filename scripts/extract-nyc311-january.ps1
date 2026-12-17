#Requires -Version 7.5
# Bounded public-data extraction. Never changes the original learning sample.
$ErrorActionPreference = 'Stop'
$extractDirectory = Join-Path (Split-Path $PSScriptRoot -Parent) 'data/extracts/nyc311_dot_pothole_2025_01'
if (Test-Path -LiteralPath $extractDirectory) {
    throw 'The January extract directory already exists. Inspect it rather than overwriting it.'
}
$extractFields = @('unique_key', 'created_date', 'closed_date', 'agency', 'complaint_type', 'descriptor', 'status', 'resolution_description')
$extractFilter = "agency = 'DOT' AND complaint_type = 'Street Condition' AND descriptor = 'Pothole' AND created_date >= '2025-01-01T00:00:00' AND created_date < '2025-02-01T00:00:00'"

function Get-OfficialResponse($Query) {
    $queryText = ($Query.GetEnumerator() | ForEach-Object {
        [uri]::EscapeDataString($_.Key) + '=' + [uri]::EscapeDataString($_.Value)
    }) -join '&'
    $url = 'https://data.cityofnewyork.us/resource/erm2-nwe9.json?' + $queryText
    $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 60
    [PSCustomObject]@{
        Url = $url
        RetrievedAtUtc = [DateTime]::UtcNow.ToString('o')
        Content = $response.Content
        Rows = @($response.Content | ConvertFrom-Json -DateKind String)
    }
}

$dailyQuery = [ordered]@{
    '$select' = 'date_trunc_ymd(created_date) AS created_day,count(*) AS record_count'
    '$where' = $extractFilter
    '$group' = 'date_trunc_ymd(created_date)'
    '$order' = 'created_day ASC'
    '$limit' = '32'
}
Write-Output 'Step 1: checking daily counts before extraction.'
$before = Get-OfficialResponse $dailyQuery
$expectedCount = [long](($before.Rows | ForEach-Object { [long]$_.record_count } | Measure-Object -Sum).Sum)
if ($expectedCount -le 0 -or $expectedCount -gt 10000) {
    throw 'Count is zero or exceeds the 10,000-row safety cap. Review the plan before extracting.'
}
$extractQuery = [ordered]@{
    '$select' = $extractFields -join ','
    '$where' = $extractFilter
    '$order' = 'created_date ASC, unique_key ASC'
    '$limit' = '10000'
}
Write-Output "Step 2: retrieving the bounded January cohort (expected $expectedCount rows)."
$response = Get-OfficialResponse $extractQuery
$rows = $response.Rows
if ($rows.Count -ne $expectedCount -or $rows.Count -gt 10000) {
    throw 'Returned row count differs from the checked cohort or exceeds the cap. Nothing will be saved.'
}
Write-Output 'Step 3: rechecking daily counts and validating records.'
$after = Get-OfficialResponse $dailyQuery
$ids = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
$actualDaily = @{}
$missingFields = [ordered]@{}
foreach ($field in $extractFields) { $missingFields[$field] = 0 }
$missingClosure = 0
$invalidClosure = 0
$negativeIntervals = 0
foreach ($row in $rows) {
    foreach ($field in $extractFields) {
        if ([string]::IsNullOrWhiteSpace([string]$row.$field)) { $missingFields[$field]++ }
    }
    if ([string]::IsNullOrWhiteSpace($row.unique_key) -or -not $ids.Add($row.unique_key)) {
        throw 'Missing or repeated request identifier. No validated extract will be saved.'
    }
    $created = [DateTime]::MinValue
    if (-not [DateTime]::TryParse($row.created_date, [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::None, [ref]$created) -or
        $created -lt [DateTime]'2025-01-01' -or $created -ge [DateTime]'2025-02-01' -or
        $row.agency -cne 'DOT' -or $row.complaint_type -cne 'Street Condition' -or $row.descriptor -cne 'Pothole') {
        throw 'Invalid creation date or record outside the planned cohort.'
    }
    $day = $created.ToString('yyyy-MM-dd')
    if (-not $actualDaily.ContainsKey($day)) { $actualDaily[$day] = 0 }
    $actualDaily[$day]++
    if ([string]::IsNullOrWhiteSpace($row.closed_date)) { $missingClosure++; continue }
    $closed = [DateTime]::MinValue
    if (-not [DateTime]::TryParse($row.closed_date, [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::None, [ref]$closed)) {
        $invalidClosure++
    } elseif ($closed -lt $created) { $negativeIntervals++ }
}
foreach ($check in @($before, $after)) {
    $expectedDaily = @{}
    foreach ($entry in $check.Rows) {
        $day = $entry.created_day.Substring(0, 10)
        if ($expectedDaily.ContainsKey($day) -or $day -lt '2025-01-01' -or $day -ge '2025-02-01') {
            throw 'Unexpected or repeated day in aggregate response.'
        }
        $expectedDaily[$day] = [long]$entry.record_count
    }
    if ($expectedDaily.Count -ne $actualDaily.Count -or $rows.Count -ne $expectedCount) {
        throw 'Count or day coverage mismatch. Investigate truncation or source changes before saving.'
    }
    foreach ($day in $expectedDaily.Keys) {
        if (-not $actualDaily.ContainsKey($day) -or $actualDaily[$day] -ne $expectedDaily[$day]) {
            throw 'Daily counts changed or extraction is incomplete. No validated extract will be saved.'
        }
    }
}
$statusCounts = @($rows | Group-Object status | ForEach-Object { [ordered]@{ status = $_.Name; count = $_.Count } })
$quality = [ordered]@{
    row_count = $rows.Count; unique_ids = $ids.Count; missing_fields = $missingFields
    missing_closure_dates = $missingClosure; invalid_closure_dates = $invalidClosure
    closure_before_creation = $negativeIntervals; status_counts = $statusCounts
    daily_counts_reconciled_before_and_after = $true
    note = 'Checks describe recorded values, not confirmed repairs, SLA compliance or snapshot immutability.'
}
New-Item -ItemType Directory -Path $extractDirectory | Out-Null
$jsonPath = Join-Path $extractDirectory 'records.json'
[IO.File]::WriteAllText($jsonPath, $response.Content, [Text.UTF8Encoding]::new($false))
$rows | Select-Object -Property $extractFields | Export-Csv -LiteralPath (Join-Path $extractDirectory 'records.csv') -NoTypeInformation -Encoding utf8
$quality | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $extractDirectory 'quality-summary.json') -Encoding utf8
$provenance = [ordered]@{
    source_url = $response.Url; query = $extractQuery; retrieved_at_utc = $response.RetrievedAtUtc
    sha256_saved_json = (Get-FileHash -LiteralPath $jsonPath -Algorithm SHA256).Hash
    row_count = $rows.Count
    before = [ordered]@{ url = $before.Url; retrieved_at_utc = $before.RetrievedAtUtc; rows = $before.Rows }
    after = [ordered]@{ url = $after.Url; retrieved_at_utc = $after.RetrievedAtUtc; rows = $after.Rows }
    limits = 'Sequential API reads; matching counts do not guarantee an immutable snapshot. No status/closure filter. No independent outcome verification.'
}
$provenance | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $extractDirectory 'provenance.json') -Encoding utf8
Write-Output "Step 4: saved $($rows.Count) records under $extractDirectory"
$quality | ConvertTo-Json -Depth 6
