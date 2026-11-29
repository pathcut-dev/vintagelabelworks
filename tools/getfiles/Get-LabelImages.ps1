# Gathers "Split Files" for Claude: every "picture N.png" as a smaller .jpg (same look, much smaller) and every
# .sdcut drawing (with any picture inside it taken out, since the pictures come along as the .jpg files - keeps them small).
# Packs them into zip files of under 20 MB each on your Desktop (ForClaude-1.zip, ForClaude-2.zip, ...), ready to upload
# to GitHub. Nothing in Split Files is changed.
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
# every drawing, pictures inside taken out
$cuts = Get-ChildItem $src -Recurse -Filter '*.sdcut'
$i = 0
foreach ($f in $cuts) {
  $i++; Write-Progress -Activity 'Copying drawings' -Status $f.Name -PercentComplete (100 * $i / $cuts.Count)
  try {
    $dir = Join-Path $work $f.Directory.Name; New-Item -ItemType Directory $dir -Force | Out-Null
    $dest = Join-Path $dir $f.Name
    $raw = [IO.File]::ReadAllBytes($f.FullName)
    $zipped = $raw.Length -gt 2 -and $raw[0] -eq 0x1F -and $raw[1] -eq 0x8B
    if ($zipped) {
      $gz = New-Object IO.Compression.GZipStream((New-Object IO.MemoryStream(,$raw)), [IO.Compression.CompressionMode]::Decompress)
      $rd = New-Object IO.StreamReader($gz, [Text.Encoding]::UTF8); $text = $rd.ReadToEnd(); $rd.Close()
    } else { $text = [Text.Encoding]::UTF8.GetString($raw) }
    $text = [Regex]::Replace($text, 'href="data:image/[^"]*"', 'href=""')
    $b = (New-Object Text.UTF8Encoding($false)).GetBytes($text)
    $out = [IO.File]::Create($dest)
    $gz2 = New-Object IO.Compression.GZipStream($out, [IO.Compression.CompressionLevel]::Optimal)
    $gz2.Write($b, 0, $b.Length); $gz2.Close()
  } catch { Copy-Item -LiteralPath $f.FullName -Destination $dir -Force }
}
# pack into zips under 20 MB each
Get-ChildItem $desk -Filter 'ForClaude-*.zip' | Remove-Item -Force; Remove-Item (Join-Path $desk 'ForClaude-too-big.txt') -ErrorAction SilentlyContinue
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
$big = $files | Where-Object { $_.Length -gt 20MB }
if ($big) { $big | ForEach-Object { "$($_.Directory.Name)\$($_.Name)  $([int]($_.Length/1MB)) MB" } | Set-Content (Join-Path $desk 'ForClaude-too-big.txt') }
$files = $files | Where-Object { $_.Length -le 20MB }
foreach ($f in $files) {
  if ($size + $f.Length -gt 20MB -and $batch.Count) { Pack $batch $n; $n++; $size = 0; $batch = @() }
  $batch += $f; $size += $f.Length
}
if ($batch.Count) { Pack $batch $n }
Remove-Item $work -Recurse -Force
Write-Host ""
Write-Host "Done: $n zip file(s) on your Desktop named ForClaude-1.zip ... ForClaude-$n.zip" -ForegroundColor Green
Read-Host "Press Enter to close"
