# Makes the small nationality flags T_Flag_<Country>.png (48x32, shown at 24x16). New country: add a line here, run it, import, then add it to FLAGS in build/sample.py.
Add-Type -AssemblyName System.Drawing
$W=48; $H=32
function New-Flag($Name,[scriptblock]$Draw){
  $b=New-Object Drawing.Bitmap $W,$H; $g=[Drawing.Graphics]::FromImage($b); $g.SmoothingMode='AntiAlias'; $g.InterpolationMode='HighQualityBicubic'; $g.PixelOffsetMode='HighQuality'
  & $Draw $g; $g.Dispose(); $b.Save("$PSScriptRoot\T_Flag_$Name.png",[Drawing.Imaging.ImageFormat]::Png); $b.Dispose()
}
function Get-Ink($Hex){ New-Object Drawing.SolidBrush ([Drawing.ColorTranslator]::FromHtml("#$Hex")) }
function Add-Stripes($g,$Colours,[switch]$Across){ $n=$Colours.Count; for($i=0;$i -lt $n;$i++){ if($Across){ $g.FillRectangle((Get-Ink $Colours[$i]),0,[single]($i*$H/$n),$W,[single]($H/$n+1)) } else { $g.FillRectangle((Get-Ink $Colours[$i]),[single]($i*$W/$n),0,[single]($W/$n+1),$H) } } }
# the UK flags come from the map's pictures, cropped at the sides to 3:2
foreach($c in 'England','Scotland','Wales','Northern Ireland'){
  $src=[Drawing.Image]::FromFile("$PSScriptRoot\..\UKMap\flags\$c.png"); $cw=[math]::Min($src.Width,$src.Height*1.5)
  New-Flag ($c -replace ' ','') { param($g) $a=New-Object Drawing.Imaging.ImageAttributes; $a.SetWrapMode('TileFlipXY'); $g.DrawImage($src,(New-Object Drawing.Rectangle 0,0,$W,$H),[single](($src.Width-$cw)/2),[single]0,[single]$cw,[single]$src.Height,'Pixel',$a) }
  $src.Dispose()
}
New-Flag 'Ireland' { param($g) Add-Stripes $g '169B62','FFFFFF','FF883E' }
New-Flag 'Italy'   { param($g) Add-Stripes $g '008C45','F4F9FF','CD212A' }
New-Flag 'Nigeria' { param($g) Add-Stripes $g '008753','FFFFFF','008753' }
New-Flag 'Ghana'   { param($g) Add-Stripes $g 'CE1126','FCD116','006B3F' -Across
  $p=0..9 | ForEach-Object { $r=if($_ % 2){2.1}else{5.5}; $t=$_*[math]::PI/5; New-Object Drawing.PointF ([single](24+$r*[math]::Sin($t))),([single](16.3-$r*[math]::Cos($t))) }; $g.FillPolygon((Get-Ink '000000'),[Drawing.PointF[]]$p) }
