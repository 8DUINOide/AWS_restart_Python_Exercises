Add-Type -AssemblyName System.Drawing

$rootPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$outputPath = Join-Path $rootPath "docs\redacted-screenshots"
New-Item -ItemType Directory -Path $outputPath -Force | Out-Null

$items = @(
    @{
        Source = "System Operations\168-[JAWS]-Activity - Install and Configure the AWS CLI\image (1).png"
        Output = "system-operations-168-user-overview.png"
        Rectangles = @(
            [pscustomobject]@{ X = 1680; Y = 0; Width = 237; Height = 38 }
            [pscustomobject]@{ X = 425; Y = 170; Width = 330; Height = 25 }
            [pscustomobject]@{ X = 1290; Y = 170; Width = 245; Height = 25 }
            [pscustomobject]@{ X = 1290; Y = 239; Width = 245; Height = 25 }
        )
    },
    @{
        Source = "System Operations\168-[JAWS]-Activity - Install and Configure the AWS CLI\image (2).png"
        Output = "system-operations-168-access-keys.png"
        Rectangles = @(
            [pscustomobject]@{ X = 1680; Y = 0; Width = 237; Height = 38 }
            [pscustomobject]@{ X = 410; Y = 138; Width = 480; Height = 28 }
            [pscustomobject]@{ X = 420; Y = 474; Width = 285; Height = 27 }
            [pscustomobject]@{ X = 420; Y = 681; Width = 285; Height = 27 }
        )
    },
    @{
        Source = "System Operations\168-[JAWS]-Activity - Install and Configure the AWS CLI\image (3).png"
        Output = "system-operations-168-cli-credentials.png"
        Rectangles = @(
            [pscustomobject]@{ X = 0; Y = 98; Width = 965; Height = 25 }
            [pscustomobject]@{ X = 0; Y = 122; Width = 965; Height = 25 }
            [pscustomobject]@{ X = 0; Y = 207; Width = 965; Height = 25 }
            [pscustomobject]@{ X = 0; Y = 231; Width = 965; Height = 25 }
            [pscustomobject]@{ X = 0; Y = 386; Width = 965; Height = 83 }
        )
    },
    @{
        Source = "Servers\170-[JAWS]-Activity - Create a Website on S3\image.png"
        Output = "servers-170-cli-setup.png"
        Rectangles = @(
            [pscustomobject]@{ X = 0; Y = 93; Width = 1030; Height = 49 }
            [pscustomobject]@{ X = 0; Y = 459; Width = 900; Height = 54 }
            [pscustomobject]@{ X = 920; Y = 539; Width = 300; Height = 25 }
        )
    },
    @{
        Source = "Servers\170-[JAWS]-Activity - Create a Website on S3\image (2).png"
        Output = "servers-170-s3-permissions.png"
        Rectangles = @([pscustomobject]@{ X = 1660; Y = 0; Width = 257; Height = 62 })
    },
    @{
        Source = "Servers\170-[JAWS]-Activity - Create a Website on S3\image (3).png"
        Output = "servers-170-object-ownership.png"
        Rectangles = @([pscustomobject]@{ X = 1660; Y = 0; Width = 257; Height = 62 })
    }
)

$font = New-Object System.Drawing.Font("Consolas", 13, [System.Drawing.FontStyle]::Bold)
$background = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 35, 47, 62))
$foreground = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 255, 191, 97))

foreach ($item in $items) {
    $sourceFile = Join-Path $rootPath $item.Source
    if (-not (Test-Path -LiteralPath $sourceFile -PathType Leaf)) {
        throw "Required screenshot is missing: $($item.Source)"
    }

    $bitmap = [System.Drawing.Bitmap]::new($sourceFile)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    try {
        $graphics.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAlias
        foreach ($rectangle in $item.Rectangles) {
            $x = [int]$rectangle.X
            $y = [int]$rectangle.Y
            $width = [int]$rectangle.Width
            $height = [int]$rectangle.Height
            if ($x + $width -gt $bitmap.Width -or $y + $height -gt $bitmap.Height) {
                throw "Redaction bounds exceed screenshot dimensions: $($item.Source)"
            }
            $graphics.FillRectangle($background, $x, $y, $width, $height)
            $graphics.DrawString("REDACTED", $font, $foreground, [single]($x + 7), [single]($y + 2))
        }
        $destination = Join-Path $outputPath $item.Output
        $bitmap.Save($destination, [System.Drawing.Imaging.ImageFormat]::Png)
        Write-Output "Created $($item.Output)"
    }
    finally {
        $graphics.Dispose()
        $bitmap.Dispose()
    }
}

$instructionSource = Join-Path $rootPath "Servers\170-[JAWS]-Activity - Create a Website on S3\170-[JAWS]-Activity - Create a Website on S3.txt"
$instructionDestinationDirectory = Join-Path $rootPath "Servers\170-[JAWS]-Activity - Create a Website on S3"
$instructionDestination = Join-Path $instructionDestinationDirectory "170-[JAWS]-Activity - Create a Website on S3 (redacted).txt"
$instructionText = [System.IO.File]::ReadAllText($instructionSource)
$safeInstructionText = [System.Text.RegularExpressions.Regex]::Replace(
    $instructionText,
    '(?im)(aws iam create-login-profile\s+--user-name\s+awsS3user\s+--password\s+)\S+',
    '$1[REDACTED]'
)
if ($safeInstructionText -eq $instructionText) {
    throw "Expected plaintext password command was not found in the source instruction."
}
[System.IO.File]::WriteAllText($instructionDestination, $safeInstructionText, [System.Text.UTF8Encoding]::new($false))
Write-Output "Created redacted S3 lab instruction copy"

$foreground.Dispose()
$background.Dispose()
$font.Dispose()
