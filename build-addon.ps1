param(
  [string]$Output = (Join-Path $PSScriptRoot "Cursefall.mcaddon")
)

$ErrorActionPreference = "Stop"
$runtime = "C:\Users\aidan\.cache\codex-runtimes\codex-primary-runtime\dependencies"
$python = Join-Path $runtime "python\python.exe"
$node = Join-Path $runtime "node\bin\node.exe"
$stage = Join-Path ([IO.Path]::GetTempPath()) ("cursefall-addon-" + [guid]::NewGuid())
$behavior = Join-Path $stage "Cursefall BP"
$resources = Join-Path $stage "Cursefall RP"
$zip = [IO.Path]::ChangeExtension($Output, ".zip")

try {
  & $python (Join-Path $PSScriptRoot "tools\build_textures.py")
  & $node --check (Join-Path $PSScriptRoot "scripts\main.js")

  New-Item -ItemType Directory -Path $behavior, $resources | Out-Null
  foreach ($file in @("manifest.json", "pack_icon.png")) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $file) -Destination $behavior
  }
  foreach ($folder in @("scripts", "entities", "spawn_rules")) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $folder) -Destination $behavior -Recurse
  }
  Copy-Item -Path (Join-Path $PSScriptRoot "resource_pack\*") -Destination $resources -Recurse

  if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip -Force }
  if (Test-Path -LiteralPath $Output) { Remove-Item -LiteralPath $Output -Force }
  Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $zip -CompressionLevel Optimal
  Move-Item -LiteralPath $zip -Destination $Output
  Write-Host "Built $Output"
} finally {
  if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
