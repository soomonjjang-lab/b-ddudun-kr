#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bori: replace 31 INSURER_SERVICE pdf URLs with permanent b.ddudun.kr/claim-forms URLs.
Scope: only inside the const INSURER_SERVICE block (to avoid same-named keys in other maps)."""
import hashlib, os, subprocess, sys, time

BASE = r"C:\Users\Public\bori_claim\bori_latest.js"
OUT  = r"C:\Users\Public\bori_claim\bori_patched2.js"
BACK = r"C:\Users\Public\bori_claim\bori_after2.js"
BASE_MD5 = "af005999f4bd4786465c5f2ac5f96592"
EXPECT_MD5 = "2297ec5829ee1a264d2cbc934063d869"
REMOTE = "/sdcard/StarLight/projects/\ubcf4\ub9ac/\ubcf4\ub9ac.js"
ADB = r"C:\platform-tools\adb.exe"
STAMP = "20261201claimpdf2"

MAP = [
    ('삼성화재', 'https://b.ddudun.kr/claim-forms/samsungfire.pdf'),
    ('메리츠화재', 'https://b.ddudun.kr/claim-forms/meritzfire.pdf'),
    ('DB손보', 'https://b.ddudun.kr/claim-forms/dbins.pdf'),
    ('KB손보', 'https://b.ddudun.kr/claim-forms/kbinsure.pdf'),
    ('현대해상', 'https://b.ddudun.kr/claim-forms/hyundai.pdf'),
    ('한화손보', 'https://b.ddudun.kr/claim-forms/hanwha-general.pdf'),
    ('롯데손보', 'https://b.ddudun.kr/claim-forms/lotteins.pdf'),
    ('흥국화재', 'https://b.ddudun.kr/claim-forms/heungkukfire.pdf'),
    ('농협손보', 'https://b.ddudun.kr/claim-forms/nhfire.pdf'),
    ('라이나손보', 'https://b.ddudun.kr/claim-forms/lina-general.pdf'),
    ('AIG손보', 'https://b.ddudun.kr/claim-forms/aig.pdf'),
    ('예별손보', 'https://b.ddudun.kr/claim-forms/yebyeol.pdf'),
    ('삼성생명', 'https://b.ddudun.kr/claim-forms/samsunglife.pdf'),
    ('한화생명', 'https://b.ddudun.kr/claim-forms/hanwhalife.pdf'),
    ('교보생명', 'https://b.ddudun.kr/claim-forms/kyobo.pdf'),
    ('신한라이프', 'https://b.ddudun.kr/claim-forms/shinhanlife.pdf'),
    ('KB라이프', 'https://b.ddudun.kr/claim-forms/kblife.pdf'),
    ('농협생명', 'https://b.ddudun.kr/claim-forms/nhlife.pdf'),
    ('DB생명', 'https://b.ddudun.kr/claim-forms/idblife.pdf'),
    ('동양생명', 'https://b.ddudun.kr/claim-forms/myangel.pdf'),
    ('라이나생명', 'https://b.ddudun.kr/claim-forms/lina-life.pdf'),
    ('메트라이프', 'https://b.ddudun.kr/claim-forms/metlife.pdf'),
    ('AIA생명', 'https://b.ddudun.kr/claim-forms/aia.pdf'),
    ('푸본현대생명', 'https://b.ddudun.kr/claim-forms/fubonhyundai.pdf'),
    ('처브라이프', 'https://b.ddudun.kr/claim-forms/chubblife.pdf'),
    ('IM라이프', 'https://b.ddudun.kr/claim-forms/imlife.pdf'),
    ('카디프생명', 'https://b.ddudun.kr/claim-forms/cardif.pdf'),
    ('흥국생명', 'https://b.ddudun.kr/claim-forms/heungkuklife.pdf'),
    ('ABL생명', 'https://b.ddudun.kr/claim-forms/abllife.pdf'),
    ('미래에셋생명', 'https://b.ddudun.kr/claim-forms/miraeasset.pdf'),
    ('우체국공제', 'https://b.ddudun.kr/claim-forms/epost.pdf')
]

def log(*a):
    print(*a); sys.stdout.flush()

def run(args, timeout=180):
    p = subprocess.run(args, capture_output=True, timeout=timeout)
    return p.returncode, (p.stdout or b'').decode('utf-8','replace'), (p.stderr or b'').decode('utf-8','replace')

def patch(text):
    key = 'const INSURER_SERVICE = {'
    i = text.index(key) + len(key)
    j = text.index('\n};', i)
    blk = text[i:j]
    for name, url in MAP:
        a = blk.index('"%s": {' % name)
        p = blk.index('"pdf": "', a) + len('"pdf": "')
        e = blk.index('"', p)
        blk = blk[:p] + url + blk[e:]
    out = text[:i] + blk + text[j:]
    return out, (i, j + len(out) - len(text))

def main():
    raw = open(BASE, 'rb').read()
    md5 = hashlib.md5(raw).hexdigest()
    log('base_bytes=%d base_md5=%s' % (len(raw), md5))
    if md5 != BASE_MD5:
        log('BASE_MISMATCH expected=%s' % BASE_MD5); return 2
    text = raw.decode('utf-8')
    log('base_kakaocdn=%d base_hosted=%d' % (text.count('blog.kakaocdn.net'), text.count('b.ddudun.kr/claim-forms/')))
    out, bi_bj = patch(text)
    bi, bj = bi_bj
    blob = out.encode('utf-8')
    open(OUT, 'wb').write(blob)
    omd5 = hashlib.md5(blob).hexdigest()
    log('patched_bytes=%d patched_md5=%s' % (len(blob), omd5))
    log('kakaocdn_after=%d hosted_after=%d' % (out.count('blog.kakaocdn.net'), out.count('b.ddudun.kr/claim-forms/')))
    blk = out[bi:bj]
    bad = []
    for name, url in MAP:
        a = blk.index('"%s": {' % name)
        p = blk.index('"pdf": "', a) + len('"pdf": "')
        e = blk.index('"', p)
        got = blk[p:e]
        if got != url:
            bad.append((name, got))
        log('MAP %s -> %s' % (name, got))
    log('map_mismatch=%s' % bad)
    if bad or omd5 != EXPECT_MD5:
        log('PATCH_VERIFY_FAIL expected=%s' % EXPECT_MD5); return 3
    rc, o, e = run(['node', '--check', OUT])
    log('node_check_rc=%d %s %s' % (rc, o.strip(), e.strip()))
    if rc != 0:
        log('NODE_CHECK_FAIL'); return 4
    rc, o, e = run([ADB, 'shell', "cp '%s' '%s.bak_%s'" % (REMOTE, REMOTE, STAMP)])
    log('backup rc=%d %s' % (rc, e.strip()))
    rc, o, e = run([ADB, 'push', OUT, REMOTE + '.incoming'])
    log('push rc=%d %s %s' % (rc, o.strip(), e.strip()))
    rc, o, e = run([ADB, 'shell', "cp '%s.incoming' '%s'" % (REMOTE, REMOTE)])
    log('install rc=%d %s' % (rc, e.strip()))
    run([ADB, 'shell', "rm -f '%s.incoming'" % REMOTE])
    run([ADB, 'shell', 'am force-stop dev.mooner.starlight'])
    time.sleep(2)
    run([ADB, 'shell', 'monkey -p dev.mooner.starlight -c android.intent.category.LAUNCHER 1'])
    time.sleep(25)
    rc, o, e = run([ADB, 'shell', "tail -n 30 '/sdcard/StarLight/projects/\ubcf4\ub9ac/logs.json'"])
    log('--logs-tail--'); log(o[-2500:])
    rc, o, e = run([ADB, 'pull', REMOTE, BACK])
    if os.path.exists(BACK):
        b = open(BACK, 'rb').read()
        t = b.decode('utf-8','replace')
        log('phone_md5=%s phone_kakaocdn=%d phone_hosted=%d' % (hashlib.md5(b).hexdigest(), t.count('blog.kakaocdn.net'), t.count('b.ddudun.kr/claim-forms/')))
    run([ADB, 'shell', 'monkey -p com.pickle.client -c android.intent.category.LAUNCHER 1'])
    log('DONE')
    return 0

if __name__ == '__main__':
    sys.exit(main())
