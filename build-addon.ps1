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

try {
  & $python (Join-Path $PSScriptRoot "tools\build_textures.py")
  if ($LASTEXITCODE -ne 0) { throw "Texture generation failed." }
  & $python (Join-Path $PSScriptRoot "tools\validate_accessory_textures.py")
  if ($LASTEXITCODE -ne 0) { throw "Accessory texture validation failed." }
  & $python (Join-Path $PSScriptRoot "tools\build_weapons.py")
  if ($LASTEXITCODE -ne 0) { throw "Weapon asset generation failed." }
  & $python (Join-Path $PSScriptRoot "tools\boss_attack_studio.py")
  if ($LASTEXITCODE -ne 0) { throw "Boss attack studio generation failed." }
  & $python (Join-Path $PSScriptRoot "tools\build_pillagers.py")
  if ($LASTEXITCODE -ne 0) { throw "Pillager asset generation failed." }
  & $python (Join-Path $PSScriptRoot "tools\validate_pillager_quality.py")
  if ($LASTEXITCODE -ne 0) { throw "Pillager art quality validation failed." }
  & $python (Join-Path $PSScriptRoot "tools\upgrade_concept_geometry.py")
  if ($LASTEXITCODE -ne 0) { throw "Concept geometry upgrade failed." }
  & $python (Join-Path $PSScriptRoot "tools\build_boon_master.py")
  if ($LASTEXITCODE -ne 0) { throw "Boon Master model generation failed." }
  & $python (Join-Path $PSScriptRoot "tools\build_fallen_beholder.py")
  if ($LASTEXITCODE -ne 0) { throw "Fallen Beholder asset generation failed." }
  & $python (Join-Path $PSScriptRoot "tools\paint_concept_atlases.py")
  if ($LASTEXITCODE -ne 0) { throw "Concept atlas painting failed." }
  & $python (Join-Path $PSScriptRoot "tools\validate_mutant_texture.py")
  if ($LASTEXITCODE -ne 0) { throw "Mutant concept texture validation failed." }
  & $python (Join-Path $PSScriptRoot "tools\validate_fallen_beholder.py")
  if ($LASTEXITCODE -ne 0) { throw "Fallen Beholder validation failed." }
  & $python (Join-Path $PSScriptRoot "tools\validate_entity_uvs.py")
  if ($LASTEXITCODE -ne 0) { throw "Entity UV validation failed." }
  & $python (Join-Path $PSScriptRoot "tools\validate_resource_bindings.py")
  if ($LASTEXITCODE -ne 0) { throw "Resource binding validation failed." }
  & $python (Join-Path $PSScriptRoot "tools\build_sounds.py")
  if ($LASTEXITCODE -ne 0) { throw "Sound generation failed." }
  foreach ($script in Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot "scripts") -Filter "*.js") {
    & $node --check $script.FullName
    if ($LASTEXITCODE -ne 0) { throw "JavaScript validation failed for $($script.Name)." }
  }

  New-Item -ItemType Directory -Path $behavior, $resources | Out-Null
  foreach ($file in @("manifest.json", "pack_icon.png")) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $file) -Destination $behavior
  }
  foreach ($folder in @("scripts", "entities", "spawn_rules", "items", "recipes", "loot_tables", "functions", "blocks")) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $folder) -Destination $behavior -Recurse
  }
  Copy-Item -Path (Join-Path $PSScriptRoot "resource_pack\*") -Destination $resources -Recurse

  if (Test-Path -LiteralPath $Output) { Remove-Item -LiteralPath $Output -Force }
  & $python (Join-Path $PSScriptRoot "tools\package_addon.py") $behavior $resources $Output
  if ($LASTEXITCODE -ne 0) { throw "Add-on packaging failed." }
  Write-Host "Built $Output"
} finally {
  if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
