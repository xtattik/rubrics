# Export a rubric workbook to PDF with Excel, so the printed pages can be checked by eye.
#   powershell -File rubrics/tools/export_pdf.ps1 -Workbook "rubrics/out/Physics Year 11 Outcome Rubrics.xlsx" -Pdf "C:/path/out.pdf"
# Uses its own Excel instance (never an Excel window you already have open) and closes only that one.
param(
    [Parameter(Mandatory = $true)][string]$Workbook,
    [Parameter(Mandatory = $true)][string]$Pdf
)
$ErrorActionPreference = 'Stop'
$workbookPath = (Resolve-Path -LiteralPath $Workbook).Path
$pdfPath = [System.IO.Path]::GetFullPath($Pdf)
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$excel.DisplayAlerts = $false
try {
    $book = $excel.Workbooks.Open($workbookPath, 0, $true)   # read-only
    $book.ExportAsFixedFormat(0, $pdfPath)                    # 0 = PDF
    $book.Close($false)
    Write-Output $pdfPath
}
finally {
    $excel.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($excel)
}
