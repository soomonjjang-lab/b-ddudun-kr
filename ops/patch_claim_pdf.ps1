param([string]$Target = '')
$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
$ADB = 'C:\platform-tools\adb.exe'
if (-not (Test-Path $ADB)) { $c = Get-Command adb -ErrorAction SilentlyContinue; if ($c) { $ADB = $c.Source } }
$REMOTE = '/sdcard/StarLight/projects/보리/보리.js'
$STAMP = '20261201claimpdf'
$WORK = 'C:\Users\Public\bori_claim'
New-Item -ItemType Directory -Force -Path $WORK | Out-Null
$LOCAL = Join-Path $WORK 'bori_latest.js'
$PATCHED = Join-Path $WORK 'bori_patched.js'

$MAP = @{
  '삼성화재' = 'https://b.ddudun.kr/claim-forms/samsungfire.pdf'
  '메리츠화재' = 'https://b.ddudun.kr/claim-forms/meritzfire.pdf'
  'DB손보' = 'https://b.ddudun.kr/claim-forms/dbins.pdf'
  'KB손보' = 'https://b.ddudun.kr/claim-forms/kbinsure.pdf'
  '현대해상' = 'https://b.ddudun.kr/claim-forms/hyundai.pdf'
  '한화손보' = 'https://b.ddudun.kr/claim-forms/hanwha-general.pdf'
  '롯데손보' = 'https://b.ddudun.kr/claim-forms/lotteins.pdf'
  '흥국화재' = 'https://b.ddudun.kr/claim-forms/heungkukfire.pdf'
  '농협손보' = 'https://b.ddudun.kr/claim-forms/nhfire.pdf'
  '라이나손보' = 'https://b.ddudun.kr/claim-forms/lina-general.pdf'
  'AIG손보' = 'https://b.ddudun.kr/claim-forms/aig.pdf'
  '예별손보' = 'https://b.ddudun.kr/claim-forms/yebyeol.pdf'
  '삼성생명' = 'https://b.ddudun.kr/claim-forms/samsunglife.pdf'
  '한화생명' = 'https://b.ddudun.kr/claim-forms/hanwhalife.pdf'
  '교보생명' = 'https://b.ddudun.kr/claim-forms/kyobo.pdf'
  '신한라이프' = 'https://b.ddudun.kr/claim-forms/shinhanlife.pdf'
  'KB라이프' = 'https://b.ddudun.kr/claim-forms/kblife.pdf'
  '농협생명' = 'https://b.ddudun.kr/claim-forms/nhlife.pdf'
  'DB생명' = 'https://b.ddudun.kr/claim-forms/idblife.pdf'
  '동양생명' = 'https://b.ddudun.kr/claim-forms/myangel.pdf'
  '라이나생명' = 'https://b.ddudun.kr/claim-forms/lina-life.pdf'
  '메트라이프' = 'https://b.ddudun.kr/claim-forms/metlife.pdf'
  'AIA생명' = 'https://b.ddudun.kr/claim-forms/aia.pdf'
  '푸본현대생명' = 'https://b.ddudun.kr/claim-forms/fubonhyundai.pdf'
  '처브라이프' = 'https://b.ddudun.kr/claim-forms/chubblife.pdf'
  'IM라이프' = 'https://b.ddudun.kr/claim-forms/imlife.pdf'
  '카디프생명' = 'https://b.ddudun.kr/claim-forms/cardif.pdf'
  '흥국생명' = 'https://b.ddudun.kr/claim-forms/heungkuklife.pdf'
  'ABL생명' = 'https://b.ddudun.kr/claim-forms/abllife.pdf'
  '미래에셋생명' = 'https://b.ddudun.kr/claim-forms/miraeasset.pdf'
  '우체국공제' = 'https://b.ddudun.kr/claim-forms/epost.pdf'
}

Write-Output "== ADB"
& $ADB start-server 2>&1 | Out-Null
$devs = & $ADB devices 2>&1
Write-Output ($devs -join ' | ')
$dev = ''
foreach ($l in $devs) { if ($l -match '^(\S+)\s+device$') { $dev = $Matches[1]; break } }
if (-not $dev -and $Target) { & $ADB connect $Target 2>&1 | Out-Null; Start-Sleep -Seconds 3; $devs2 = & $ADB devices 2>&1; foreach ($l in $devs2) { if ($l -match '^(\S+)\s+device$') { $dev = $Matches[1]; break } } }
if (-not $dev) { Write-Output 'NO_DEVICE'; exit 1 }
Write-Output ('dev=' + $dev)

Write-Output "== PULL LATEST"
& $ADB -s $dev pull $REMOTE $LOCAL 2>&1 | ForEach-Object { Write-Output $_ }
if (-not (Test-Path $LOCAL)) { Write-Output 'PULL_FAIL'; exit 1 }
$s = [IO.File]::ReadAllText($LOCAL, [Text.Encoding]::UTF8)
Write-Output ('bytes=' + $s.Length)
Write-Output ('md5_before=' + (Get-FileHash -Algorithm MD5 $LOCAL).Hash)
Write-Output ('kakaocdn_before=' + ([regex]::Matches($s, 'blog\.kakaocdn\.net')).Count)
Write-Output ('hosted_before=' + ([regex]::Matches($s, 'b\.ddudun\.kr/claim-forms/')).Count)

Write-Output "== PATCH"
$pdfKey = '"pdf": "'
$done = 0; $miss = @(); $other = @()
foreach ($name in $MAP.Keys) {
  $anchor = '"' + $name + '": {'
  $i = $s.IndexOf($anchor)
  if ($i -lt 0) { $miss += ($name + ':no-block'); continue }
  $p = $s.IndexOf($pdfKey, $i)
  if ($p -lt 0) { $miss += ($name + ':no-pdf'); continue }
  $st = $p + $pdfKey.Length
  $en = $s.IndexOf('"', $st)
  if ($en -lt 0) { $miss += ($name + ':no-end'); continue }
  $old = $s.Substring($st, $en - $st)
  if ($old -notlike '*kakaocdn.net*') { $other += ($name + '=' + $old) }
  $s = $s.Substring(0, $st) + $MAP[$name] + $s.Substring($en)
  $done = $done + 1
}
Write-Output ('patched=' + $done)
Write-Output ('missing=' + ($miss -join ','))
Write-Output ('old_not_kakaocdn=' + ($other -join ','))
Write-Output ('kakaocdn_after=' + ([regex]::Matches($s, 'blog\.kakaocdn\.net')).Count)
Write-Output ('hosted_after=' + ([regex]::Matches($s, 'b\.ddudun\.kr/claim-forms/')).Count)
[IO.File]::WriteAllText($PATCHED, $s, (New-Object System.Text.UTF8Encoding($false)))
Write-Output ('patched_bytes=' + (Get-Item $PATCHED).Length)

Write-Output "== NODE CHECK"
$node = (Get-Command node -ErrorAction SilentlyContinue).Source
if ($node) { $o = & $node --check $PATCHED 2>&1; Write-Output ('node_check_exit=' + $LASTEXITCODE); Write-Output ($o -join ' ') } else { Write-Output 'NODE_MISSING' }

Write-Output "== DEPLOY"
& $ADB -s $dev shell "cp '$REMOTE' '$REMOTE.bak_$STAMP'" 2>&1 | Out-Null
& $ADB -s $dev push $PATCHED ($REMOTE + '.incoming') 2>&1 | ForEach-Object { Write-Output $_ }
& $ADB -s $dev shell "cp '$REMOTE.incoming' '$REMOTE'" 2>&1 | Out-Null
& $ADB -s $dev shell "rm -f '$REMOTE.incoming'" 2>&1 | Out-Null
Write-Output ((& $ADB -s $dev shell "ls -l '$REMOTE'" 2>&1) -join ' ')

Write-Output "== RECOMPILE"
& $ADB -s $dev shell 'am force-stop dev.mooner.starlight' 2>&1 | Out-Null
Start-Sleep -Seconds 2
& $ADB -s $dev shell 'monkey -p dev.mooner.starlight -c android.intent.category.LAUNCHER 1' 2>&1 | Out-Null
Start-Sleep -Seconds 25
Write-Output '--logs-tail--'
Write-Output ((& $ADB -s $dev shell "tail -n 40 '/sdcard/StarLight/projects/보리/logs.json'" 2>&1) -join "`n")

Write-Output "== VERIFY"
$back = Join-Path $WORK 'bori_after.js'
& $ADB -s $dev pull $REMOTE $back 2>&1 | Out-Null
if (Test-Path $back) {
  $t = [IO.File]::ReadAllText($back, [Text.Encoding]::UTF8)
  Write-Output ('phone_md5=' + (Get-FileHash -Algorithm MD5 $back).Hash)
  Write-Output ('phone_kakaocdn=' + ([regex]::Matches($t, 'blog\.kakaocdn\.net')).Count)
  Write-Output ('phone_hosted=' + ([regex]::Matches($t, 'b\.ddudun\.kr/claim-forms/')).Count)
  Write-Output ('patched_md5=' + (Get-FileHash -Algorithm MD5 $PATCHED).Hash)
}

Write-Output "== RETURN"
& $ADB -s $dev shell 'monkey -p com.pickle.client -c android.intent.category.LAUNCHER 1' 2>&1 | Out-Null
Write-Output 'DONE'
