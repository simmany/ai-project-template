# Read-only application lookup. Do not start external applications.
$programs = 'git', 'python3', 'python', 'py', 'uv', 'node', 'bun', 'claude', 'codex', 'gemini', 'antigravity', 'agy'
foreach ($program in $programs) {
    $item = Get-Command -Name $program -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    $location = if ($null -eq $item) { 'not found' } else { $item.Source }
    [PSCustomObject]@{ Tool = $program; Path = $location }
}
Write-Information 'Path lookup only. Optional commands may be absent.' -InformationAction Continue
