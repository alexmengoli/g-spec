[CmdletBinding()]
param([switch]$Once)

$ErrorActionPreference = 'Stop'

function Find-ProjectRoot {
    $location = (Get-Location -PSProvider FileSystem).ProviderPath
    if ($location -eq $PSHOME) { $location = [Environment]::CurrentDirectory }
    $folder = [IO.DirectoryInfo]$location
    $project = $null
    while ($null -ne $folder) {
        if (Test-Path -LiteralPath (Join-Path $folder.FullName '.git')) { return $folder.FullName }
        if (!$project -and ((Test-Path -LiteralPath (Join-Path $folder.FullName '.g-spec') -PathType Container) -or
                (Test-Path -LiteralPath (Join-Path $folder.FullName 'specs') -PathType Container))) {
            $project = $folder.FullName
        }
        $folder = $folder.Parent
    }
    return $project
}

function ConvertTo-PlainText([string]$Text) {
    return (($Text -replace '\s+', ' ') -replace '[\x00-\x1f\x7f-\x9f]', '').Trim()
}

function Read-Scalar([string]$Text) {
    $Text = $Text.Trim()
    if (!$Text -or $Text[0] -notin '"', "'") { return $Text -replace '(^|\s+)#.*$', '' }
    $quote = $Text[0]
    $value = New-Object Text.StringBuilder
    for ($index = 1; $index -lt $Text.Length; $index++) {
        $character = $Text[$index]
        if ($quote -eq '"' -and $character -eq '\') {
            $index++
            if ($index -ge $Text.Length) { break }
            $character = $Text[$index]
            if ($character -cmatch '^[nrt]$') { $character = ' ' }
        } elseif ($character -eq $quote) {
            if ($quote -ne "'" -or $Text[$index + 1] -ne $quote) {
                if ($Text.Substring($index + 1).Trim() -match '^(#.*)?$') { return $value.ToString() }
                return ''
            }
            $index++
        }
        [void]$value.Append($character)
    }
    return ''
}

function Read-Metadata([string]$Path) {
    $data = @{}
    $block = ''
    $reader = [IO.File]::OpenText($Path)
    try {
        if ($reader.ReadLine() -notmatch '^---\s*$') { throw 'Missing YAML front matter.' }
        while ($null -ne ($line = $reader.ReadLine())) {
            if ($line -match '^---\s*$') { return $data }
            if ($block -and $line -match '^[ \t]') {
                $data[$block] += ' ' + $line.Trim()
                continue
            }
            if ($line -match '^\s*$') { continue }
            $block = ''
            if ($line -cnotmatch '^(id|title|design|graybox|refinement):(.*)$') { continue }
            $field = $Matches[1]
            $raw = $Matches[2].Trim()
            if ($data.ContainsKey($field)) { throw "Duplicate $field field." }
            if ($raw -match '^[>|][+-]?(\s+#.*)?$') {
                $data[$field] = ''
                $block = $field
            } else {
                $data[$field] = Read-Scalar $raw
            }
        }
        throw 'Unclosed YAML front matter.'
    } finally {
        $reader.Dispose()
    }
}

function Read-Spec([string]$Path, [string]$Relative) {
    $file = [IO.Path]::GetFileName($Relative)
    $folder = if ($Relative.Contains('/')) { $Relative.Substring(0, $Relative.LastIndexOf('/')) } else { '.' }
    $row = @{ File = (ConvertTo-PlainText $file); Folder = $folder }
    try {
        $data = Read-Metadata $Path
        $expected = $Relative.Substring(0, $Relative.Length - 3)
        if ($data.id -cne $expected -or $expected -cnotmatch '^[a-z0-9]+(-[a-z0-9]+)*(/[a-z0-9]+(-[a-z0-9]+)*)*$') {
            throw "Expected a canonical ID matching $(ConvertTo-PlainText $expected)."
        }
        $row.Title = ConvertTo-PlainText $data.title
        if (!$row.Title) { throw 'Expected a non-empty title.' }
        if ($data.design -cnotmatch '^(draft|approved)$') { throw 'Invalid or missing design state.' }
        foreach ($phase in 'graybox', 'refinement') {
            if ($data[$phase] -cnotmatch '^(pending|in_progress|in_review|completed|stale|not_applicable)$') {
                throw "Invalid or missing $phase state."
            }
        }
        $row.Design = $data.design
        $row.Graybox = $data.graybox
        $row.Refinement = $data.refinement
    } catch {
        $row.Title = if ($_.Exception.GetBaseException() -is [IO.IOException]) { 'Could not read this file.' } else { $_.Exception.Message }
        $row.Design = 'invalid'
        $row.Graybox = $row.Refinement = '-'
    }
    return $row
}

function Select-TextPart([string]$Text, [int]$Width) {
    if ($Text.Length -le $Width) { return $Text }
    if ([char]::IsHighSurrogate($Text[$Width - 1])) { $Width-- }
    $part = $Text.Substring(0, $Width)
    $space = $part.LastIndexOf(' ')
    if ($space -gt 0) { return $part.Substring(0, $space) }
    return $part
}

function Format-Color([string]$Text, [string]$Style) {
    if ($script:color -and $Style) { return "$script:escape[$($Style)m$Text$script:escape[0m" }
    return $Text
}

function Format-State([string]$Value, [int]$Width) {
    return Format-Color ($script:labels[$Value].PadRight($Width)) $script:styles[$Value]
}

function Format-Row($Row, [int]$FileWidth, [int]$TitleWidth) {
    $indent = '  '
    $nameWidth = $FileWidth - $indent.Length
    $file = $Row.File
    $title = $Row.Title
    $first = $true
    do {
        $filePart = Select-TextPart $file $nameWidth
        $titlePart = Select-TextPart $title $TitleWidth
        $line = $indent + $filePart.PadRight($nameWidth) + '  ' + $titlePart.PadRight($TitleWidth)
        if ($first) {
            $line += '  ' + (Format-State $Row.Design 8) + '  ' + (Format-State $Row.Graybox 11) + '  ' + (Format-State $Row.Refinement 11)
        }
        $line.TrimEnd()
        $first = $false
        $file = $file.Substring($filePart.Length)
        $title = $title.Substring($titlePart.Length).TrimStart()
    } while ($file -or $title)
}

function Format-Progress([int]$Total, [int]$Done) {
    if ($Total) { return "$Done/$Total" }
    return 'N/A'
}

function Get-Snapshot([string]$Root, [int]$Width) {
    $directory = Join-Path $Root 'specs'
    $rows = @()
    if (Test-Path -LiteralPath $directory -PathType Container) {
        [string[]]$paths = @(Get-ChildItem -LiteralPath $directory -File -Recurse -Filter '*.md' -ErrorAction SilentlyContinue |
            Where-Object { $_.Extension -ceq '.md' -and !($_.Attributes -band [IO.FileAttributes]::ReparsePoint) } |
            ForEach-Object { $_.FullName })
        [Array]::Sort($paths, [StringComparer]::Ordinal)
        $rows = @(foreach ($path in $paths) {
            Read-Spec $path ($path.Substring($directory.Length + 1).Replace('\', '/'))
        })
    }

    $valid = @($rows | Where-Object { $_.Design -ne 'invalid' })
    $graybox = @($valid | Where-Object { $_.Graybox -ne 'not_applicable' })
    $refinement = @($valid | Where-Object { $_.Refinement -ne 'not_applicable' })
    $designProgress = Format-Progress $valid.Count @($valid | Where-Object { $_.Design -eq 'approved' }).Count
    $grayProgress = Format-Progress $graybox.Count @($graybox | Where-Object { $_.Graybox -eq 'completed' }).Count
    $finalProgress = Format-Progress $refinement.Count @($refinement | Where-Object { $_.Refinement -eq 'completed' }).Count
    $summary = "Design $designProgress  |  Graybox $grayProgress  |  Refinement $finalProgress"
    if ($rows.Count -gt $valid.Count) { $summary += "  |  Invalid files: $($rows.Count - $valid.Count)" }
    if (!$rows.Count) { $summary += '  |  No specs found' }

    $Width = [Math]::Max(66, $Width)
    $fileWidth = [Math]::Min(32, [int][Math]::Floor($Width / 4))
    $titleWidth = $Width - $fileWidth - 38
    Format-Color ' G-SPEC / SPEC DASHBOARD  |  LIVE ' '1;37;48;2;128;0;255'
    $summary
    ''
    $header = 'File'.PadRight($fileWidth) + '  ' + 'Title'.PadRight($titleWidth) + '  Design    Graybox      Refinement'
    Format-Color $header '1;38;2;191;128;255'
    foreach ($group in ($rows | Group-Object -Property { $_.Folder } -CaseSensitive)) {
        $label = if ($group.Name -eq '.') { 'specs/' } else { (ConvertTo-PlainText $group.Name) + '/' }
        Format-Color $label '1;38;2;191;128;255'
        foreach ($row in $group.Group) { Format-Row $row $fileWidth $titleWidth }
    }
}

$root = Find-ProjectRoot
if (!$root) { throw 'No Git repository or g-spec project found.' }
$terminal = $Host.Name -eq 'ConsoleHost' -and ![Console]::IsOutputRedirected
$virtualTerminal = $terminal -and $Host.UI.SupportsVirtualTerminal
$script:color = $virtualTerminal -and !$env:NO_COLOR
$script:escape = [char]27
$script:labels = @{
    draft = 'Draft'; approved = 'Approved'; pending = 'Pending'; in_progress = 'In progress'
    in_review = 'In review'; completed = 'Completed'; stale = 'Stale'; not_applicable = 'N/A'; invalid = 'Invalid'; '-' = '-'
}
$script:styles = @{
    approved = '1;32'; completed = '1;32'; in_progress = '36'; in_review = '33'; stale = '31'
    invalid = '31'; draft = '2'; pending = '2'; not_applicable = '2'
}

$previous = ''
do {
    $width = if ($terminal -and [Console]::WindowWidth -gt 0) { [Console]::WindowWidth } else { 80 }
    $current = (Get-Snapshot $root $width) -join "`n"
    if ($current -cne $previous) {
        if ($terminal -and !$Once) {
            if ($virtualTerminal) { [Console]::Write("$script:escape[H$script:escape[2J") } else { Clear-Host }
        }
        Write-Output $current
        $previous = $current
    }
    if (!$Once) { Start-Sleep -Seconds 1 }
} until ($Once)