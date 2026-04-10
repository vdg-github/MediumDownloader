<#
.SYNOPSIS
    Professional Medium Article Extractor Pipeline.
.DESCRIPTION
    This script is the main orchestration pipeline for extracting, parsing, and rendering Medium articles completely offline. It automatically interfaces with the Medium Mobile GraphQL API to bypass anti-framing constraints and paywalls.
    It produces an entirely offline HTML reading experience featuring modern Dark Mode typography and Vanilla Web Component image zooming out-of-the-box, with no external dependencies.
.PARAMETER Url
    The direct URL of the Medium article to download.
.PARAMETER NoImages
    Switch flag to disable downloading high-resolution images to local storage. When present, images will link to Medium servers.
.PARAMETER Raw
    Switch flag to render a basic, unstyled generic HTML output instead of the interactive Dark Mode UI component. Useful for legacy system integration or further text processing.
.EXAMPLE
    .\download.ps1 "https://medium.com/p/1cb3d44fc669"
    Extracts the article, creates the Dark Mode self-contained HTML file, and downloads all image assets to a local isolated folder.
.EXAMPLE
    .\download.ps1 "https://medium.com/p/1cb3d44fc669" -NoImages
    Extracts the text and styling, but skips high-resolution image asset payload downloads.
.EXAMPLE
    .\download.ps1 "https://medium.com/p/1cb3d44fc669" -Raw
    Bypasses UI component injection and falls back to vanilla semantic HTML tags (<img>) without custom Dark Mode CSS.
#>
param (
    [Parameter(Position=0)]
    [string]$Url,
    
    [Parameter()]
    [switch]$NoImages,
    
    [Parameter()]
    [switch]$Raw
)

$ErrorActionPreference = 'Stop'

# Configure console output encoding to prevent display issues
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "`n=== Medium Content Extractor ===" -ForegroundColor Yellow

if ([string]::IsNullOrWhiteSpace($Url)) {
    $Url = Read-Host "Please specify the target Medium URL"
}

if ([string]::IsNullOrWhiteSpace($Url)) {
    Write-Host "[-] URL not provided. Terminating process." -ForegroundColor Red
    exit
}

Write-Host "`n[1/2] Initializing GraphQL payload extraction..." -ForegroundColor Cyan
$dumperOutput = & python .\Medium_GraphQL_Dumper.py "$Url"

$jsonFile = $null
foreach ($line in $dumperOutput) {
    Write-Host $line
    if ($line -match 'Raw JSON saved to:\s*(.*\.json)') {
        $jsonFile = $matches[1].Trim()
    }
}

if ($jsonFile -and (Test-Path $jsonFile)) {
    Write-Host "`n[2/2] Data retrieved successfully. Compiling Abstract Syntax Tree to HTML..." -ForegroundColor Cyan
    
    $rendererArgs = @($jsonFile)
    if ($NoImages) {
        $rendererArgs += "--no-images"
    }
    if ($Raw) {
        $rendererArgs += "--raw"
    }
    
    $rendererOutput = & python .\Medium_JSON_Renderer.py @rendererArgs
    
    foreach ($line in $rendererOutput) {
        Write-Host $line
    }
    
    # Cleanup intermediate artifacts
    Remove-Item $jsonFile -Force
    Write-Host "`n[+] SUCCESS: HTML document compiled and finalized." -ForegroundColor Green
} else {
    Write-Host "`n[-] ERROR: Extraction failed. No corresponding JSON payload generated." -ForegroundColor Red
}
