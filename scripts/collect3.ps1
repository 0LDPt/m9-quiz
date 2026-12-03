param(
  [int]$MaxCount = 3,
  [string]$OutFile = 'D:\DeepSeek\caucm9\test3.jsonl',
  [int]$Total = 3520,
  [int]$StartFrom = 0
)
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes

$ErrorActionPreference = 'Continue'
$root = [System.Windows.Automation.AutomationElement]::RootElement
$prevLabel = ([string][char]0x4E0A) + ([char]0x4E00) + ([char]0x9898)
$nextLabel = ([string][char]0x4E0B) + ([char]0x4E00) + ([char]0x9898)
$ansLabel = ([string][char]0x6B63) + ([char]0x786E) + ([char]0x7B54) + ([char]0x6848)   # zheng que da an
$anaLabel = ([string][char]0x539F) + ([char]0x89E3) + ([char]0x6790)                      # yuan jie xi
$aiLabel = ([string][char]0x4F7F) + ([char]0x7528) + ([char]0x6DF1) + ([char]0x5EA6)       # shi yong shen du
$cardLabel = ([string][char]0x7B54) + ([char]0x9898) + ([char]0x5361)                      # da ti ka
$utf8 = New-Object System.Text.UTF8Encoding($false)

function Get-EdgeWindow {
  $classCond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ClassNameProperty, 'Chrome_WidgetWin_1')
  $wins = $root.FindAll([System.Windows.Automation.TreeScope]::Children, $classCond)
  $best = $null
  foreach ($w in $wins) {
    $p = Get-Process -Id $w.Current.ProcessId -ErrorAction SilentlyContinue
    $r = $w.Current.BoundingRectangle
    if ($p -and $p.ProcessName -eq 'msedge' -and $r.Width -gt 1000) { $best = $w }
  }
  return $best
}
function Get-Doc($win) {
  $c = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Document)
  return $win.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $c)
}
function Get-PageText($doc) {
  try {
    $tp = $doc.GetCurrentPattern([System.Windows.Automation.TextPattern]::Pattern)
    return $tp.DocumentRange.GetText(300000)
  } catch { return '' }
}
function Get-QuestionNumber($text) {
  $m = [regex]::Match($text, '(\d+)/' + $Total + '\u3001')
  if ($m.Success) { return [int]$m.Groups[1].Value }
  return -1
}
function Parse-Question($text) {
  $m = [regex]::Match($text, '(\d+)/' + $Total + '\u3001')
  if (-not $m.Success) { return $null }
  $n = [int]$m.Groups[1].Value
  $tail = $text.Substring($m.Index + $m.Length)
  $lines = $tail -split "`n"
  $clean = @()
  foreach ($l in $lines) {
    $v = $l.Trim()
    if ($v.Length -eq 0) { continue }
    $clean += $v
    if ($clean.Count -ge 80) { break }
  }
  $end = -1
  for ($i=0; $i -lt $clean.Count; $i++) { if ($clean[$i] -eq $prevLabel) { $end = $i; break } }
  if ($end -lt 0) { $end = [Math]::Min($clean.Count, 40) }
  $block = @()
  for ($i = 0; $i -lt $end; $i++) { $block += $clean[$i] }
  if ($block.Count -eq 0) { return $null }
  $head = $text.Substring(0, $m.Index)
  $hl = $head -split "`n"
  $qtype = ''
  for ($j = $hl.Count - 1; $j -ge 0; $j--) { $v = $hl[$j].Trim(); if ($v.Length -gt 0) { $qtype = $v; break } }
  $qtext = $block[0]
  $opts = @()
  $i = 1
  while ($i -lt $block.Count) {
    $cur = $block[$i]
    if ($cur -match '^[A-H]$') {
      if ($i + 1 -lt $block.Count) { $opts += @($cur, $block[$i+1]); $i += 2 } else { $opts += @($cur, ''); $i += 1 }
    } else {
      if ($opts.Count -eq 0) { $qtext = $qtext + ' ' + $cur }
      $i += 1
    }
  }
  # answer + analysis from the same line list
  $answer = ''
  $analysis = ''
  $ai = -1
  for ($i=0; $i -lt $clean.Count; $i++) {
    if ($clean[$i].StartsWith($ansLabel)) { $ai = $i; break }
  }
  if ($ai -ge 0) {
    $rest = $clean[$ai].Substring($ansLabel.Length)
    $letters = ''
    foreach ($ch in $rest.ToCharArray()) { $s = [string]$ch; if ($s -match '^[A-H]$') { $letters += $s } }
    $answer = $letters
    for ($i=$ai+1; $i -lt $clean.Count; $i++) {
      if ($clean[$i] -eq $anaLabel) {
        $parts = @()
        for ($j=$i+1; $j -lt $clean.Count; $j++) {
          $v = $clean[$j]
          if ($v.StartsWith($aiLabel) -or $v -eq $cardLabel -or $v -eq $prevLabel) { break }
          if ($v -eq ([string][char]0x96BE) -or $v -eq ([string][char]0x5EA6)) { break }
          $parts += $v
          if ($parts.Count -ge 25) { break }
        }
        $analysis = ($parts -join "`n")
        break
      }
    }
  }
  return [pscustomobject]@{ N=$n; QType=$qtype; Q=$qtext; Options=$opts; Answer=$answer; Analysis=$analysis }
}

$edge = Get-EdgeWindow
if (-not $edge) { Write-Output "NO_EDGE"; exit 1 }
$doc = Get-Doc $edge
if (-not $doc) { Write-Output "NO_DOC"; exit 1 }

$count = 0
$lastN = -1
$stall = 0
while ($count -lt $MaxCount) {
  $text = Get-PageText $doc
  if ($text.Length -lt 100) { Start-Sleep -Milliseconds 500; $stall++; if ($stall -gt 10) { break }; continue }
  $q = Parse-Question $text
  if ($q -eq $null) { Start-Sleep -Milliseconds 500; $stall++; if ($stall -gt 5) { break }; continue }
  if ($q.N -ne $lastN) {
    if ($q.N -ge $StartFrom) {
      $line = '{"n":' + $q.N + ',"qtype":' + (ConvertTo-Json $q.QType -Compress) + ',"q":' + (ConvertTo-Json $q.Q -Compress) + ',"options":' + (ConvertTo-Json $q.Options -Compress) + ',"answer":' + (ConvertTo-Json $q.Answer -Compress) + ',"analysis":' + (ConvertTo-Json $q.Analysis -Compress) + '}'
      [System.IO.File]::AppendAllText($OutFile, $line + "`n", $utf8)
      $count++
      Write-Output ("SAVED n=" + $q.N + " ans=" + $q.Answer + " ana=" + $q.Analysis.Length)
    }
    $lastN = $q.N
    $stall = 0
  }
  if ($q.N -ge $Total) { Write-Output "REACHED_END"; break }
  $nc = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, $nextLabel)
  $btn = $edge.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $nc)
  if (-not $btn) { Write-Output "NO_NEXT_BTN"; break }
  try { $btn.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke() } catch { Write-Output ("INVOKE_ERR " + $_.Exception.Message); break }
  $changed = $false
  for ($k=0; $k -lt 60; $k++) {
    Start-Sleep -Milliseconds 120
    $n2 = Get-QuestionNumber (Get-PageText $doc)
    if ($n2 -gt 0 -and $n2 -ne $lastN) { $changed = $true; break }
  }
  if (-not $changed) { Write-Output ("STALL_AT n=" + $lastN); $stall++; if ($stall -ge 2) { break } }
}
Write-Output ("DONE count=" + $count + " lastN=" + $lastN)
