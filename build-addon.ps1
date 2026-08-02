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

function Invoke-PythonStage([string]$RelativeScript, [string]$FailureMessage) {
  $scriptPath = Join-Path $PSScriptRoot $RelativeScript
  for ($attempt = 1; $attempt -le 3; $attempt++) {
    & $python $scriptPath
    if ($LASTEXITCODE -eq 0) { return }
    if ($attempt -lt 3) {
      Write-Warning "$FailureMessage Retrying transient file write ($attempt/3)."
      Start-Sleep -Milliseconds 750
    }
  }
  throw $FailureMessage
}

try {
  Invoke-PythonStage "tools\build_textures.py" "Texture generation failed."
  Invoke-PythonStage "tools\build_guide_books.py" "Guide book generation failed."
  Invoke-PythonStage "tools\validate_guide_books.py" "Guide book validation failed."
  Invoke-PythonStage "tools\validate_accessory_textures.py" "Accessory texture validation failed."
  Invoke-PythonStage "tools\build_weapons.py" "Weapon asset generation failed."
  Invoke-PythonStage "tools\validate_held_weapons.py" "Held weapon animation validation failed."
  Invoke-PythonStage "tools\boss_attack_studio.py" "Boss attack studio generation failed."
  Invoke-PythonStage "tools\build_pillagers.py" "Pillager asset generation failed."
  Invoke-PythonStage "tools\validate_pillager_quality.py" "Pillager art quality validation failed."
  Invoke-PythonStage "tools\upgrade_concept_geometry.py" "Concept geometry upgrade failed."
  Invoke-PythonStage "tools\build_boon_master.py" "Boon Master model generation failed."
  Invoke-PythonStage "tools\build_fallen_beholder.py" "Fallen Beholder asset generation failed."
  Invoke-PythonStage "tools\build_reward_items.py" "Boss reward item generation failed."
  Invoke-PythonStage "tools\paint_concept_atlases.py" "Concept atlas painting failed."
  Invoke-PythonStage "tools\validate_mutant_texture.py" "Mutant concept texture validation failed."
  Invoke-PythonStage "tools\validate_fallen_beholder.py" "Fallen Beholder validation failed."
  Invoke-PythonStage "tools\validate_item_texture_quality.py" "Custom item texture validation failed."
  Invoke-PythonStage "tools\validate_boon_dungeon.py" "Boon dungeon validation failed."
  Invoke-PythonStage "tools\validate_entity_uvs.py" "Entity UV validation failed."
  Invoke-PythonStage "tools\validate_resource_bindings.py" "Resource binding validation failed."
  Invoke-PythonStage "tools\build_sounds.py" "Sound generation failed."
  Invoke-PythonStage "tools\validate_content_log_regressions.py" "Minecraft content-log regression validation failed."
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
