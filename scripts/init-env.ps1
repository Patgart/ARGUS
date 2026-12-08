# SPDX-License-Identifier: AGPL-3.0-only
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$target = Join-Path $root '.env'
$contents = Get-Content -Raw -LiteralPath (Join-Path $root '.env.example')
foreach ($key in @('ARGUS_DB_ADMIN_PASSWORD', 'ARGUS_DB_PASSWORD', 'ARGUS_MIGRATION_PASSWORD', 'ARGUS_BROKER_PASSWORD')) {
    $secret = [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(32)).ToLowerInvariant()
    $contents = $contents -replace "(?m)^${key}=(?=\r?$)", "$key=$secret"
}
$stream = [IO.File]::Open($target, [IO.FileMode]::CreateNew)
try {
    $bytes = [Text.Encoding]::UTF8.GetBytes($contents)
    $stream.Write($bytes, 0, $bytes.Length)
} finally {
    $stream.Dispose()
}
Write-Output 'Created .env with generated development passwords.'
