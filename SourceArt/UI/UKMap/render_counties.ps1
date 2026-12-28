# Renders the club-creator county map of the United Kingdom from Natural Earth (public domain).
# Usage: powershell -File render_counties.ps1 <admin1_10m.geojson> <map_units_50m.geojson> <outDir>
# Outputs: T_UKMap_Base/North/Midlands/South.png (full map), T_UKC_NN.png (one cropped highlight per county),
#          counties.json (names, country, half, box as 0-1 fractions of the map, half view rects), grid.txt (click grid).
param([string]$Admin1, [string]$Units, [string]$OutDir)
Add-Type -AssemblyName System.Drawing
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force $OutDir | Out-Null

# --- county assignment ---------------------------------------------------------------
# England: Natural Earth region_sub is ~the ceremonial county; these fix the exceptions.
$engFix = @{
  'Bath and North East Somerset'='Somerset'; 'North Somerset'='Somerset'; 'South Gloucestershire'='Gloucestershire'
  'East Riding of Yorkshire'='East Riding of Yorkshire'; 'Kingston upon Hull'='East Riding of Yorkshire'
  'North East Lincolnshire'='Lincolnshire'; 'North Lincolnshire'='Lincolnshire'
  'Middlesbrough'='North Yorkshire'; 'Redcar and Cleveland'='North Yorkshire'
  'Halton'='Cheshire'; 'Wigan'='Greater Manchester'; 'City'='Greater London'
  'Isles of Scilly'='Cornwall'; 'Isle of Wight'='Isle of Wight'
}
$northEng = @('Northumberland','Tyne and Wear','Durham','Cumbria','Lancashire','Merseyside','Greater Manchester','Cheshire',
              'North Yorkshire','West Yorkshire','South Yorkshire','East Riding of Yorkshire')
# The official East Midlands + West Midlands regions.
$midEng = @('Derbyshire','Leicestershire','Lincolnshire','Northamptonshire','Nottinghamshire','Rutland',
            'Herefordshire','Shropshire','Staffordshire','Warwickshire','West Midlands','Worcestershire')
# Wales: the 8 preserved counties.
$wal = @{ 'Conwy'='Clwyd'; 'Denbighshire'='Clwyd'; 'Flintshire'='Clwyd'; 'Wrexham'='Clwyd'; 'Anglesey'='Gwynedd'; 'Gwynedd'='Gwynedd'
  'Carmarthenshire'='Dyfed'; 'Ceredigion'='Dyfed'; 'Pembrokeshire'='Dyfed'; 'Powys'='Powys'
  'Swansea'='West Glamorgan'; 'Neath Port Talbot'='West Glamorgan'; 'Bridgend'='Mid Glamorgan'; 'Merthyr Tydfil'='Mid Glamorgan'
  'Rhondda, Cynon, Taff'='Mid Glamorgan'; 'Cardiff'='South Glamorgan'; 'Vale of Glamorgan'='South Glamorgan'
  'Blaenau Gwent'='Gwent'; 'Caerphilly'='Gwent'; 'Monmouthshire'='Gwent'; 'Newport'='Gwent'; 'Torfaen'='Gwent' }
# Northern Ireland: the 6 counties, built from the old 26 districts (approximate where districts cross county lines).
$ni = @{ 'Antrim'='Antrim'; 'Ballymena'='Antrim'; 'Ballymoney'='Antrim'; 'Carrickfergus'='Antrim'; 'Larne'='Antrim'; 'Moyle'='Antrim'
  'Newtownabbey'='Antrim'; 'Belfast'='Antrim'; 'Lisburn'='Antrim'; 'Ards'='Down'; 'Banbridge'='Down'; 'Castlereagh'='Down'; 'Down'='Down'
  'North Down'='Down'; 'Newry and Mourne'='Down'; 'Armagh'='Armagh'; 'Craigavon'='Armagh'; 'Derry'='Londonderry'; 'Coleraine'='Londonderry'
  'Limavady'='Londonderry'; 'Magherafelt'='Londonderry'; 'Dungannon'='Tyrone'; 'Omagh'='Tyrone'; 'Strabane'='Tyrone'; 'Mid Ulster'='Tyrone'
  'Fermanagh'='Fermanagh' }
# Scotland: council areas, names tidied.
$sco = @{ 'North Ayshire'='North Ayrshire'; 'Perthshire and Kinross'='Perth and Kinross'; 'Eilean Siar'='Western Isles'; 'Shetland Islands'='Shetland' }

$data = Get-Content -Raw $Admin1 | ConvertFrom-Json
$counties = @{}   # key "Country|County" -> ArrayList of geometries
foreach ($f in $data.features) {
  $p = $f.properties
  if ($p.adm0_a3 -ne 'GBR') { continue }
  $country = $p.geonunit
  switch ($country) {
    'England'          { $c = if ($engFix.ContainsKey($p.name)) { $engFix[$p.name] } else { $p.region_sub } }
    'Wales'            { $c = $wal[$p.name] }
    'Northern Ireland' { $c = $ni[$p.name] }
    'Scotland'         { $c = if ($sco.ContainsKey($p.name)) { $sco[$p.name] } else { $p.name } }
  }
  if (-not $c) { throw "no county for $country / $($p.name)" }
  $key = "$country|$c"
  if (-not $counties.ContainsKey($key)) { $counties[$key] = New-Object System.Collections.ArrayList }
  [void]$counties[$key].Add($f.geometry)
}

# --- projection (same as the original map: equirectangular, lon squashed by cos 55.4) ---
$lonMin = -10.8; $lonMax = 2.0; $latMin = 49.8; $latMax = 61.0
$k = [math]::Cos(55.4 * [math]::PI / 180)
$H = 2048
$W = [int]([math]::Round($H * (($lonMax - $lonMin) * $k) / ($latMax - $latMin)))
function PX([double]$lon) { ($lon - $lonMin) * $k / (($lonMax - $lonMin) * $k) * $W }
function PY([double]$lat) { ($latMax - $lat) / ($latMax - $latMin) * $H }
function Add-Geom($path, $geom) {
  $polys = New-Object System.Collections.ArrayList
  if ($geom.type -eq 'Polygon') { [void]$polys.Add($geom.coordinates) } else { foreach ($q in $geom.coordinates) { [void]$polys.Add($q) } }
  foreach ($poly in $polys) { foreach ($ring in $poly) {
    $pts = foreach ($xy in $ring) { New-Object System.Drawing.PointF ([single](PX $xy[0])), ([single](PY $xy[1])) }
    if ($pts.Count -ge 3) { $path.AddPolygon([System.Drawing.PointF[]]$pts) }
  } }
}

# Ordered list: North first (Scotland, NI, England), then Midlands + South mixed (England), then Wales; A-Z inside each group.
# Midlands shares the South's sort slot so county indices (textures, click grid) stay the same.
$order = @{ 'N|Scotland'=0; 'N|Northern Ireland'=1; 'N|England'=2; 'M|England'=3; 'S|England'=3; 'S|Wales'=4 }
$list = foreach ($key in $counties.Keys) {
  $country, $name = $key.Split('|')
  $half = if ($country -eq 'Wales') { 'S' } elseif ($country -eq 'England') { if ($northEng -contains $name) { 'N' } elseif ($midEng -contains $name) { 'M' } else { 'S' } } else { 'N' }
  $path = New-Object System.Drawing.Drawing2D.GraphicsPath; $path.FillMode = 'Winding'
  foreach ($g in $counties[$key]) { Add-Geom $path $g }
  [pscustomobject]@{ Name=$name; Country=$country; Half=$half; Path=$path; Sort=('{0}|{1}' -f $order["$half|$country"], $name) }
}
$list = @($list | Sort-Object Sort)
foreach ($n in $northEng + $midEng) { if (-not ($list | Where-Object { $_.Name -eq $n })) { throw "county $n missing" } }

function New-Canvas([int]$w, [int]$h, [bool]$aa) {
  $bmp = New-Object System.Drawing.Bitmap $w, $h, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.SmoothingMode = if ($aa) { 'AntiAlias' } else { 'None' }
  $g.Clear([System.Drawing.Color]::Transparent)
  @($bmp, $g)
}
function Save($bmp, $name) { $bmp.Save((Join-Path $OutDir $name), [System.Drawing.Imaging.ImageFormat]::Png) }

# --- base map: muted neighbours, each country a slightly different green, thin county borders ---
$unitData = Get-Content -Raw $Units | ConvertFrom-Json
$bmp, $g = New-Canvas $W $H $true
$muted = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 70, 80, 74))
foreach ($f in $unitData.features) { if (@('Ireland', 'Isle of Man') -contains $f.properties.GEOUNIT) {
  $p = New-Object System.Drawing.Drawing2D.GraphicsPath; $p.FillMode = 'Winding'; Add-Geom $p $f.geometry; $g.FillPath($muted, $p) } }
$tint = @{ 'England'=@(58,110,72); 'Scotland'=@(52,98,88); 'Wales'=@(74,112,62); 'Northern Ireland'=@(62,104,80) }
foreach ($c in $list) { $t = $tint[$c.Country]; $g.FillPath((New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, $t[0], $t[1], $t[2]))), $c.Path) }
# Borders only where the county changes (incl. coast), from an un-antialiased ID image; merged councils show no inner lines.
$idBmp, $ig = New-Canvas $W $H $false
for ($j = 0; $j -lt $list.Count; $j++) { $ig.FillPath((New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, ($j + 1), 0, 0))), $list[$j].Path) }
$ig.Dispose()
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System.Drawing; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public static class Edges {
  public static Bitmap Make(Bitmap id, int argb) {
    int w = id.Width, h = id.Height; var r = new Rectangle(0, 0, w, h);
    var d = id.LockBits(r, ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
    var src = new int[w * h]; Marshal.Copy(d.Scan0, src, 0, src.Length); id.UnlockBits(d);
    var dst = new int[w * h];
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
      int a = src[y * w + x]; int ka = (a >> 24) == 0 ? 0 : ((a >> 16) & 255);
      bool edge = false;
      if (x + 1 < w) { int b = src[y * w + x + 1]; int kb = (b >> 24) == 0 ? 0 : ((b >> 16) & 255); if (kb != ka) edge = true; }
      if (y + 1 < h) { int b = src[(y + 1) * w + x]; int kb = (b >> 24) == 0 ? 0 : ((b >> 16) & 255); if (kb != ka) edge = true; }
      if (edge) { dst[y * w + x] = argb; if (x + 1 < w) dst[y * w + x + 1] = argb; }
    }
    var o = new Bitmap(w, h, PixelFormat.Format32bppArgb);
    var od = o.LockBits(r, ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
    Marshal.Copy(dst, 0, od.Scan0, dst.Length); o.UnlockBits(od); return o;
  }
}
'@
$edges = [Edges]::Make($idBmp, [System.Drawing.Color]::FromArgb(170, 225, 235, 225).ToArgb())
$g.DrawImage($edges, 0, 0, $W, $H); $edges.Dispose()
Save $bmp 'T_UKMap_Base.png'; $g.Dispose(); $bmp.Dispose()

# --- region overlays: each country's flag as one big picture, cut to the outline of its counties in that region ---
# flags/<country>.png: public domain, from Wikimedia Commons. Northern Ireland = the Ulster Banner (the football team's flag).
$regionTex = [ordered]@{ N='T_UKMap_North.png'; M='T_UKMap_Midlands.png'; S='T_UKMap_South.png' }
$rim = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(255, 12, 20, 50)), 6.0; $rim.LineJoin = 'Round'
foreach ($hf in $regionTex.Keys) {
  $bmp, $g = New-Canvas $W $H $true
  foreach ($grp in ($list | Where-Object { $_.Half -eq $hf } | Group-Object Country)) {
    $area = New-Object System.Drawing.Drawing2D.GraphicsPath; $area.FillMode = 'Winding'
    $fit = New-Object System.Drawing.Drawing2D.GraphicsPath
    foreach ($c in $grp.Group) {
      $area.AddPath($c.Path, $false)
      if (@('Orkney', 'Orkney Islands', 'Shetland', 'Western Isles') -notcontains $c.Name) { $fit.AddPath($c.Path, $false) }  # far islands would drag the flag off the mainland
    }
    $r = $fit.GetBounds()
    $img = [System.Drawing.Image]::FromFile((Join-Path $PSScriptRoot "flags\$($grp.Name).png"))
    $sx = $r.Width / $img.Width; $sy = $r.Height / $img.Height
    if ($grp.Name -eq 'Northern Ireland') { $sx = $sy = [math]::Max($sx, $sy) }  # keep the emblem in proportion; plain crosses can stretch
    $brush = New-Object System.Drawing.TextureBrush $img, ([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)
    $brush.Transform = New-Object System.Drawing.Drawing2D.Matrix ([single]$sx), 0, 0, ([single]$sy), ([single]($r.X + ($r.Width - $img.Width * $sx) / 2)), ([single]($r.Y + ($r.Height - $img.Height * $sy) / 2))
    $g.DrawPath($rim, $area)  # under the fill, so only the outer edge shows and touching white flags stay separate
    $g.FillPath($brush, $area); $brush.Dispose(); $img.Dispose()
  }
  Save $bmp $regionTex[$hf]; $g.Dispose(); $bmp.Dispose()
}

# --- one cropped highlight per county + its box ---
$hl = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(220, 255, 205, 60))
$hlPen = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(255, 255, 245, 200)), 2.0
$out = @(); $i = 0
foreach ($c in $list) {
  $b = $c.Path.GetBounds()
  $x0 = [math]::Max(0, [math]::Floor($b.X) - 3); $y0 = [math]::Max(0, [math]::Floor($b.Y) - 3)
  $x1 = [math]::Min($W, [math]::Ceiling($b.Right) + 3); $y1 = [math]::Min($H, [math]::Ceiling($b.Bottom) + 3)
  $bmp, $g = New-Canvas ([int]($x1 - $x0)) ([int]($y1 - $y0)) $true
  $g.TranslateTransform(-$x0, -$y0); $g.FillPath($hl, $c.Path)
  $tex = 'T_UKC_{0:D2}' -f $i
  Save $bmp "$tex.png"; $g.Dispose(); $bmp.Dispose()
  $out += [pscustomobject]@{ name=$c.Name; country=$c.Country; half=$c.Half; tex=$tex
    x=[math]::Round($x0 / $W, 5); y=[math]::Round($y0 / $H, 5); w=[math]::Round(($x1 - $x0) / $W, 5); h=[math]::Round(($y1 - $y0) / $H, 5) }
  $i++
}

# View rect per region = union of its county boxes + 3% margin (the screen panel takes this shape, capped by the space left of the list).
function View($hv) {
  $s = $out | Where-Object { $_.half -eq $hv }
  $x0 = ($s | ForEach-Object { $_.x } | Measure-Object -Minimum).Minimum; $y0 = ($s | ForEach-Object { $_.y } | Measure-Object -Minimum).Minimum
  $x1 = ($s | ForEach-Object { $_.x + $_.w } | Measure-Object -Maximum).Maximum; $y1 = ($s | ForEach-Object { $_.y + $_.h } | Measure-Object -Maximum).Maximum
  $x0 -= 0.03; $y0 -= 0.03; $x1 += 0.03; $y1 += 0.03
  $uw = $x1 - $x0; $vh = $y1 - $y0
  @([math]::Round($x0, 4), [math]::Round($y0, 4), [math]::Round($uw, 4), [math]::Round($vh, 4))
}
$views = @(View 'N') + @(View 'M') + @(View 'S')

# --- click grid: one char per cell, code 256 + county index ('.' = sea / none) ---
$cols = 266; $rows = 410
$bmp = $idBmp
$lines = for ($r = 0; $r -lt $rows; $r++) {
  $sb = New-Object System.Text.StringBuilder
  for ($q = 0; $q -lt $cols; $q++) {
    $px = $bmp.GetPixel([math]::Min([int](($q + 0.5) / $cols * $W), $W - 1), [math]::Min([int](($r + 0.5) / $rows * $H), $H - 1))
    if ($px.A -gt 0 -and $px.R -gt 0) { [void]$sb.Append([char](256 + $px.R - 1)) } else { [void]$sb.Append('.') }
  }
  $sb.ToString()
}
$bmp.Dispose()
[IO.File]::WriteAllLines((Join-Path $OutDir 'grid.txt'), [string[]]$lines, (New-Object System.Text.UTF8Encoding $false))
@{ counties=$out; views=$views; cols=$cols; rows=$rows; W=$W; H=$H } | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 (Join-Path $OutDir 'counties.json')

# --- self-check: every county is clickable somewhere, grid has the declared size ---
$all = $lines -join ''
$missing = @(); for ($j = 0; $j -lt $list.Count; $j++) { if ($all.IndexOf([char](256 + $j)) -lt 0) { $missing += $list[$j].Name } }
if ($lines.Count -ne $rows -or ($lines | Where-Object { $_.Length -ne $cols })) { throw 'grid size wrong' }
"W=$W H=$H counties=$($list.Count) north=$(@($out | Where-Object half -eq 'N').Count) midlands=$(@($out | Where-Object half -eq 'M').Count) south=$(@($out | Where-Object half -eq 'S').Count) views=$($views -join ',')"
if ($missing.Count) { "NOT CLICKABLE: $($missing -join ', ')" }
