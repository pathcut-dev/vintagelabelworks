# Gathers the pictures from "Split Files" for Claude: every "picture N.png" as a smaller .jpg (same look, much smaller),
# plus 3 sample .sdcut files (to test whether Claude can read that file type). Packs them into zip files of
# under 24 MB each on your Desktop (ForClaude-1.zip, ForClaude-2.zip, ...), ready to upload to GitHub.
$ErrorActionPreference = 'Stop'
$src = 'C:\Users\matts\Desktop\Split Files'
if (-not (Test-Path $src)) { $src = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Split Files' }
$desk = Split-Path $src -Parent
$work = Join-Path $desk 'ForClaude-work'
if (Test-Path $work) { Remove-Item $work -Recurse -Force }
New-Item -ItemType Directory $work | Out-Null
Add-Type -AssemblyName System.Drawing
$codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$ep = New-Object System.Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality, [long]90)
$max = 2400
$pics = Get-ChildItem $src -Recurse -Filter '*.png'
$i = 0
foreach ($p in $pics) {
  $i++; Write-Progress -Activity 'Making smaller copies' -Status $p.Name -PercentComplete (100 * $i / $pics.Count)
  try {
    $img = [System.Drawing.Image]::FromFile($p.FullName)
    $s = [Math]::Min(1.0, $max / [Math]::Max($img.Width, $img.Height))
    $w = [int]($img.Width * $s); $h = [int]($img.Height * $s)
    $bmp = New-Object System.Drawing.Bitmap $w, $h
    $g = [System.Drawing.Graphics]::FromImage($bmp); $g.Clear([System.Drawing.Color]::White)
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.DrawImage($img, 0, 0, $w, $h)
    $dir = Join-Path $work $p.Directory.Name
    New-Item -ItemType Directory $dir -Force | Out-Null
    $bmp.Save((Join-Path $dir ($p.BaseName + '.jpg')), $codec, $ep)
    $g.Dispose(); $bmp.Dispose(); $img.Dispose()
  } catch { Write-Warning "Skipped $($p.FullName): $_" }
}
# three small sample design files
$samples = @('Rusnok\Rusnok - FORWARD OFF REVERSE.sdcut', 'Tap Drill Sizes\Tap Drill Sizes - shape 1.sdcut', 'Delta labels\Delta labels - ON WHITE (CMYK RED).sdcut')
foreach ($f in $samples) {
  $full = Join-Path $src $f
  if (Test-Path -LiteralPath $full) {
    $dir = Join-Path $work (Split-Path $f -Parent); New-Item -ItemType Directory $dir -Force | Out-Null
    Copy-Item -LiteralPath $full -Destination $dir
  }
}
# pack into zips under 24 MB each
Get-ChildItem $desk -Filter 'ForClaude-*.zip' | Remove-Item -Force
$files = Get-ChildItem $work -Recurse -File | Sort-Object FullName
$n = 1; $size = 0; $batch = @()
function Pack($list, $num) {
  $stage = Join-Path $work ("_zip$num"); New-Item -ItemType Directory $stage | Out-Null
  foreach ($f in $list) {
    $d = Join-Path $stage $f.Directory.Name; New-Item -ItemType Directory $d -Force | Out-Null
    Copy-Item -LiteralPath $f.FullName -Destination $d
  }
  Compress-Archive -Path (Join-Path $stage '*') -DestinationPath (Join-Path $desk "ForClaude-$num.zip")
}
foreach ($f in $files) {
  if ($size + $f.Length -gt 24MB -and $batch.Count) { Pack $batch $n; $n++; $size = 0; $batch = @() }
  $batch += $f; $size += $f.Length
}
if ($batch.Count) { Pack $batch $n }
Remove-Item $work -Recurse -Force
Write-Host ""
Write-Host "Done: $n zip file(s) on your Desktop named ForClaude-1.zip ... ForClaude-$n.zip" -ForegroundColor Green
Read-Host "Press Enter to close"
