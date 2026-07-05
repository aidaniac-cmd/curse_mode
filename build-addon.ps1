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
$bundle = Join-Path $stage "bundle"
$zip = [IO.Path]::ChangeExtension($Output, ".zip")

try {
  & $python (Join-Path $PSScriptRoot "tools\build_textures.py")
  if ($LASTEXITCODE -ne 0) { throw "Texture generation failed." }
  & $python (Join-Path $PSScriptRoot "tools\upgrade_concept_geometry.py")
  if ($LASTEXITCODE -ne 0) { throw "Concept geometry upgrade failed." }
  & $python (Join-Path $PSScriptRoot "tools\paint_concept_atlases.py")
  if ($LASTEXITCODE -ne 0) { throw "Concept atlas painting failed." }
  & $python (Join-Path $PSScriptRoot "tools\validate_entity_uvs.py")
  if ($LASTEXITCODE -ne 0) { throw "Entity UV validation failed." }
  & $python (Join-Path $PSScriptRoot "tools\build_sounds.py")
  & $node --check (Join-Path $PSScriptRoot "scripts\main.js")
  & $node --check (Join-Path $PSScriptRoot "scripts\rings.js")
  & $node --check (Join-Path $PSScriptRoot "scripts\artifacts.js")
  & $node --check (Join-Path $PSScriptRoot "scripts\celestial.js")

  New-Item -ItemType Directory -Path $behavior, $resources, $bundle | Out-Null
  foreach ($file in @("manifest.json", "pack_icon.png")) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $file) -Destination $behavior
  }
  foreach ($folder in @("scripts", "entities", "spawn_rules", "items", "recipes", "loot_tables", "functions", "blocks")) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $folder) -Destination $behavior -Recurse
  }
  Copy-Item -Path (Join-Path $PSScriptRoot "resource_pack\*") -Destination $resources -Recurse

  $bpZip = Join-Path $stage "Cursefall-Behavior.zip"
  $rpZip = Join-Path $stage "Cursefall-Resources.zip"
  Compress-Archive -Path (Join-Path $behavior "*") -DestinationPath $bpZip -CompressionLevel Optimal
  Compress-Archive -Path (Join-Path $resources "*") -DestinationPath $rpZip -CompressionLevel Optimal
  Move-Item -LiteralPath $bpZip -Destination (Join-Path $bundle "Cursefall-Behavior.mcpack")
  Move-Item -LiteralPath $rpZip -Destination (Join-Path $bundle "Cursefall-Resources.mcpack")

  if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip -Force }
  if (Test-Path -LiteralPath $Output) { Remove-Item -LiteralPath $Output -Force }
  Compress-Archive -Path (Join-Path $bundle "*") -DestinationPath $zip -CompressionLevel Optimal
  Move-Item -LiteralPath $zip -Destination $Output
  Write-Host "Built $Output"
} finally {
  if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
