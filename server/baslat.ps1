# I Like History saha API'sini baslatir (uvicorn 0.0.0.0:8099).
#
# Acilista Gorev Zamanlayici cagirir; elle calistirmak icin de kullanilabilir.
# Yonetim paneli bu betikte KAPALI (ILH_YONETIM=0): panelde kimlik dogrulama
# yok, saha agina acilmamali. Paneli acmak icin ILH_YONETIM=1 ile calistir.
$ErrorActionPreference = 'Stop'
$kok = 'C:\Users\Kıvanç\PycharmProjects\ilikehistory\server'
Set-Location $kok

if (-not $env:ILH_YONETIM) { $env:ILH_YONETIM = '0' }
$env:PYTHONIOENCODING = 'utf-8'

$gunluk = 'C:\Users\Kıvanç\.abacusai-bot\session-home\api.log'
& "$kok\.venv\Scripts\python.exe" -m uvicorn app.main:app `
    --host 0.0.0.0 --port 8099 *>> $gunluk
