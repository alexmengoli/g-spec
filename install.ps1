[CmdletBinding()]
param([Parameter(Position = 0)][string]$Destination = '.')

$ErrorActionPreference = 'Stop'

function Get-InstallItem($Path, [switch]$Directory) {
    $item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if ($item -and (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
                    ($item.PSIsContainer -ne $Directory.IsPresent))) {
        $kind = if ($Directory) { 'directory' } else { 'file' }
        throw "Expected a regular ${kind}: $Path"
    }
    return $item
}

function Install-File($Source, $Target) {
    $item = Get-InstallItem $Target
    if ($mode -ne 'copy') { return }

    $temporary = Join-Path (Split-Path -Parent $Target) ".g-spec-install-$([guid]::NewGuid())"
    try {
        [IO.File]::Copy($Source, $temporary)
        if ($item) {
            [IO.File]::Replace($temporary, $Target, [NullString]::Value)
        } else {
            [IO.File]::Move($temporary, $Target)
        }
    } finally {
        [IO.File]::Delete($temporary)
    }
}

function Install-Tree($Source, $Target) {
    $null = Get-InstallItem $Target -Directory
    if ($mode -eq 'copy') { $null = [IO.Directory]::CreateDirectory($Target) }
    foreach ($entry in Get-ChildItem -LiteralPath $Source) {
        $path = Join-Path $Target $entry.Name
        if ($entry.PSIsContainer) {
            Install-Tree $entry.FullName $path
        } else {
            Install-File $entry.FullName $path
        }
    }
}

$downloadDirectory = $null
try {
    $sourceRoot = $PSScriptRoot
    if (!$sourceRoot -or !(Test-Path -LiteralPath (Join-Path $sourceRoot 'VERSION') -PathType Leaf)) {
        $repository = 'alexmengoli/g-spec'
        $release = Invoke-RestMethod -Uri "https://api.github.com/repos/$repository/releases/latest" -UseBasicParsing
        $tag = [string]$release.tag_name
        if ($tag -cnotmatch '^v[0-9]+\.[0-9]+\.[0-9]+$') {
            throw "Invalid GitHub release version: $tag"
        }

        $downloadDirectory = [IO.Directory]::CreateDirectory(
            (Join-Path ([IO.Path]::GetTempPath()) "g-spec-install-$([guid]::NewGuid())")
        )
        $package = "g-spec-$tag"
        $archive = Join-Path $downloadDirectory.FullName 'release.zip'
        Invoke-WebRequest -Uri "https://github.com/$repository/releases/download/$tag/$package.zip" -OutFile $archive -UseBasicParsing
        if ($PSVersionTable.PSEdition -eq 'Desktop') {
            Add-Type -AssemblyName System.IO.Compression.FileSystem
        }
        $extracted = Join-Path $downloadDirectory.FullName 'package'
        [IO.Compression.ZipFile]::ExtractToDirectory($archive, $extracted)
        $sourceRoot = Join-Path $extracted $package
    }

    $versionPath = Join-Path $sourceRoot 'VERSION'
    if (!(Test-Path -LiteralPath $versionPath -PathType Leaf)) { throw 'The release is missing its VERSION file.' }
    $version = ([string](Get-Content -LiteralPath $versionPath -Raw)).Trim()
    if (!$version) { throw 'The release version is empty.' }
    if ($downloadDirectory -and $version -cne $tag) { throw "Expected release $tag, found $version." }

    # Windows PowerShell can start in PSHOME when its process directory contains brackets.
    if ($PWD.ProviderPath -eq $PSHOME -and [Environment]::CurrentDirectory -match '[\[\]]') {
        Push-Location -LiteralPath ([Environment]::CurrentDirectory)
        try {
            $destinationPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Destination)
        } finally {
            Pop-Location
        }
    } else {
        $destinationPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Destination)
    }
    $null = [IO.Directory]::CreateDirectory($destinationPath)
    $skillsPath = Join-Path $destinationPath '.agents/skills'
    $frameworkPath = Join-Path $destinationPath '.g-spec/framework'
    foreach ($path in '.agents', '.agents/skills', '.g-spec', '.g-spec/framework') {
        $null = Get-InstallItem (Join-Path $destinationPath $path) -Directory
    }
    $existing = [IO.Directory]::Exists($frameworkPath)
    $trees = @{}
    foreach ($skill in 'init', 'discover', 'graybox', 'asset', 'refine', 'status', 'change') {
        $name = "g-spec-$skill"
        $source = Join-Path $sourceRoot "skills/$name"
        if (!(Test-Path -LiteralPath (Join-Path $source 'SKILL.md') -PathType Leaf)) {
            throw "Missing release skill: $name"
        }
        $target = Join-Path $skillsPath $name
        if ([IO.Directory]::Exists($target)) { $existing = $true }
        $trees[$source] = $target
    }
    foreach ($name in 'templates', 'tools') {
        $trees[(Join-Path $sourceRoot $name)] = Join-Path $frameworkPath $name
    }
    $migrations = Join-Path $sourceRoot 'migrations'
    $hasMigrations = Test-Path -LiteralPath $migrations -PathType Container
    if ($hasMigrations) { $trees[$migrations] = Join-Path $frameworkPath 'migrations' }

    $files = 'README.md', 'GUIDE.md', 'LICENSE', 'VERSION'
    $mode = 'check'
    foreach ($source in $trees.Keys) { Install-Tree $source $trees[$source] }
    foreach ($name in $files) {
        if (!(Test-Path -LiteralPath (Join-Path $sourceRoot $name) -PathType Leaf)) {
            throw "Missing release file: $name"
        }
        $null = Get-InstallItem (Join-Path $frameworkPath $name)
    }

    if ($existing) {
        Write-Host "Existing g-spec installation found. Replace shipped files with ${version}? [y/N] " -NoNewline
        if ((Read-Host) -ne 'y') {
            Write-Host 'Installation cancelled.'
            return
        }
    }
    $mode = 'copy'
    foreach ($source in $trees.Keys) { Install-Tree $source $trees[$source] }
    foreach ($name in $files) {
        Install-File (Join-Path $sourceRoot $name) (Join-Path $frameworkPath $name)
    }

    Write-Host "Installed g-spec $version in $destinationPath."
    if ($existing -and $hasMigrations) { Write-Host 'For an initialized project, follow the migration steps under .g-spec/framework/migrations/.' }
    if (!$existing) { Write-Host 'Open the game folder in your coding agent. Invoke $g-spec-init or ask it to follow .agents/skills/g-spec-init/SKILL.md.' }
} catch {
    throw "g-spec installation failed: $($_.Exception.Message)"
} finally {
    if ($downloadDirectory) { $downloadDirectory.Delete($true) }
}
