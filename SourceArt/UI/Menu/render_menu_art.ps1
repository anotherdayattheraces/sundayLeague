# Renders the menu button and background textures (broadcast style, original art).
# Run: powershell -File render_menu_art.ps1   -> writes PNGs next to this script, then re-import them in UE.
Add-Type -AssemblyName System.Drawing
$out = $PSScriptRoot
function RoundRect([float]$x, [float]$y, [float]$w, [float]$h, [float]$r) {
    $p = New-Object System.Drawing.Drawing2D.GraphicsPath
    $p.AddArc($x, $y, 2*$r, 2*$r, 180, 90); $p.AddArc($x+$w-2*$r, $y, 2*$r, 2*$r, 270, 90)
    $p.AddArc($x+$w-2*$r, $y+$h-2*$r, 2*$r, 2*$r, 0, 90); $p.AddArc($x, $y+$h-2*$r, 2*$r, 2*$r, 90, 90)
    $p.CloseFigure(); return $p
}
function C($a, $r, $g, $b) { [System.Drawing.Color]::FromArgb($a, $r, $g, $b) }

function Button($name, $top, $bottom, $edge) {
    $W = 1024; $H = 96; $R = 14
    $bmp = New-Object System.Drawing.Bitmap $W, $H, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = 'AntiAlias'; $g.Clear([System.Drawing.Color]::Transparent)
    $shape = RoundRect 1 1 ($W-2) ($H-2) $R
    # body: vertical gradient
    $body = New-Object System.Drawing.Drawing2D.LinearGradientBrush (New-Object System.Drawing.Rectangle 0,0,$W,$H), $top, $bottom, 90
    $g.FillPath($body, $shape)
    # gloss: bright upper half fading out
    $g.SetClip($shape)
    $gloss = New-Object System.Drawing.Drawing2D.LinearGradientBrush (New-Object System.Drawing.Rectangle 0,0,$W,([int]($H*0.5))), (C 150 255 255 255), (C 25 255 255 255), 90
    $g.FillRectangle($gloss, 0, 0, $W, [int]($H*0.48))
    # diagonal sheen streak
    $sheen = New-Object System.Drawing.SolidBrush (C 28 255 255 255)
    $pts = [System.Drawing.PointF[]]@((New-Object System.Drawing.PointF 600,0),(New-Object System.Drawing.PointF 700,0),(New-Object System.Drawing.PointF 640,$H),(New-Object System.Drawing.PointF 540,$H))
    $g.FillPolygon($sheen, $pts)
    # bottom glow line (reflected light)
    $glow = New-Object System.Drawing.Drawing2D.LinearGradientBrush (New-Object System.Drawing.Rectangle 0,([int]($H*0.75)),$W,([int]($H*0.25))), (C 0 255 255 255), (C 60 255 255 255), 90
    $g.FillRectangle($glow, 0, [int]($H*0.75), $W, [int]($H*0.25))
    $g.ResetClip()
    # thin bright top edge + outline
    $g.DrawLine((New-Object System.Drawing.Pen (C 220 255 255 255), 2), $R, 3, $W-$R, 3)
    $g.DrawPath((New-Object System.Drawing.Pen $edge, 2), $shape)
    $bmp.Save("$out\$name.png", [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
}
Button 'T_BtnNavy' (C 255 34 64 140) (C 255 6 16 52) (C 255 70 110 200)
Button 'T_BtnRed'  (C 255 240 40 52) (C 255 130 6 18) (C 255 255 120 120)

# Background: deep navy with soft light and diagonal broadcast streaks.
$W = 1920; $H = 1080
$bmp = New-Object System.Drawing.Bitmap $W, $H
$g = [System.Drawing.Graphics]::FromImage($bmp); $g.SmoothingMode = 'AntiAlias'
$bg = New-Object System.Drawing.Drawing2D.LinearGradientBrush (New-Object System.Drawing.Rectangle 0,0,$W,$H), (C 255 10 26 78), (C 255 2 6 24), 60
$g.FillRectangle($bg, 0, 0, $W, $H)
$path = New-Object System.Drawing.Drawing2D.GraphicsPath; $path.AddEllipse(-500, -700, 2200, 1500)
$pb = New-Object System.Drawing.Drawing2D.PathGradientBrush $path
$pb.CenterColor = (C 90 60 110 230); $pb.SurroundColors = [System.Drawing.Color[]]@((C 0 0 0 0))
$g.FillPath($pb, $path)
foreach ($s in @(@(1150, 240, 26), @(1330, 120, 18), @(1480, 300, 34), @(1700, 160, 14), @(980, 90, 12))) {
    $sx = $s[0]; $sw = $s[1]; $a = $s[2]
    $b = New-Object System.Drawing.SolidBrush (C $a 120 160 255)
    $pts = [System.Drawing.PointF[]]@((New-Object System.Drawing.PointF $sx,0),(New-Object System.Drawing.PointF ($sx+$sw),0),(New-Object System.Drawing.PointF ($sx+$sw-600),$H),(New-Object System.Drawing.PointF ($sx-600),$H))
    $g.FillPolygon($b, $pts)
}
# red accent sweep along the bottom
$rb = New-Object System.Drawing.SolidBrush (C 200 200 16 32)
$g.FillPolygon($rb, [System.Drawing.PointF[]]@((New-Object System.Drawing.PointF 0,1010),(New-Object System.Drawing.PointF $W,960),(New-Object System.Drawing.PointF $W,975),(New-Object System.Drawing.PointF 0,1025)))
$bmp.Save("$out\T_MenuBG.png", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
"ok"
