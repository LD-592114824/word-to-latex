param(
  [ValidateSet('preflight','prepare','convert','validate','compile','render','package','all')]
  [string]$Stage = 'preflight',
  [string]$Python = '',
  [string]$Config = 'migration_config.yaml'
)
$ErrorActionPreference = 'Stop'
$paperRoot = $PSScriptRoot
$paperConfig = Join-Path $env:LOCALAPPDATA 'word-to-latex\runtime.json'
$paperRuntime = $null
if (Test-Path -LiteralPath $paperConfig) {
  $paperRuntime = Get-Content -LiteralPath $paperConfig -Raw -Encoding UTF8 | ConvertFrom-Json
}
$paperPython = $Python
if (-not $paperPython) { $paperPython = $env:WORD_TO_LATEX_PYTHON }
if (-not $paperPython -and $paperRuntime) { $paperPython = $paperRuntime.python_executable }
if (-not $paperPython) { throw 'Python runtime not configured. Run the delivery setup_windows.ps1, or pass -Python.' }
if (-not (Test-Path -LiteralPath $paperPython)) { throw "Python not found: $paperPython" }
if ($paperRuntime -and $paperRuntime.tex_bin) { $env:PATH = "$($paperRuntime.tex_bin);$env:PATH" }
$env:PYTHONIOENCODING = 'utf-8'
Push-Location -LiteralPath $paperRoot
try {
  & $paperPython (Join-Path $paperRoot 'scripts\run_pipeline.py') --stage $Stage --config $Config
  $paperCode = $LASTEXITCODE
} finally { Pop-Location }
exit $paperCode
