# .docx dosyasını Microsoft Word ile PDF'e çevirir (görsel kontrol için).
# Kullanım: powershell -File to_pdf.ps1 -Docx <girdi.docx> -Pdf <çıktı.pdf> [-From 1 -To 5]
param([Parameter(Mandatory = $true)][string]$Docx, [Parameter(Mandatory = $true)][string]$Pdf,
      [int]$From = 0, [int]$To = 0)
# PDF başka bir programda açıksa Word üzerine yazamaz ve görünmez bir uyarıda takılır: önceden kontrol et
if (Test-Path $Pdf) {
    try { $f = [IO.File]::Open((Resolve-Path $Pdf).Path, 'Open', 'ReadWrite', 'None'); $f.Close() }
    catch { Write-Error "PDF başka bir programda açık, önce kapatın: $Pdf"; exit 1 }
}
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open((Resolve-Path $Docx).Path, $false, $true)
    if ($From -gt 0) { $doc.ExportAsFixedFormat($Pdf, 17, $false, 0, 3, $From, $To) }  # 3 = wdExportFromTo
    else { $doc.ExportAsFixedFormat($Pdf, 17) }   # 17 = wdExportFormatPDF
    "Sayfa sayısı: $($doc.ComputeStatistics(2))"
    $doc.Close($false)
} finally {
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}
