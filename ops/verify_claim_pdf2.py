#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, subprocess, time, datetime
ADB = r"C:\platform-tools\adb.exe"
D = "100.97.193.108:5555"
DIR = "/sdcard/StarLight/projects/\ubcf4\ub9ac"
LOCAL = r"C:\Users\Public\bori_claim\logs_check.json"

def sh(cmd):
    p = subprocess.run([ADB, "-s", D, "shell", cmd], capture_output=True)
    return (p.stdout or b'').decode('utf-8', 'replace').strip()

print('TOP1:', sh("dumpsys activity activities | grep -m2 -E 'topResumedActivity|ResumedActivity'"))
print('TOP2:', sh("dumpsys window | grep -m2 mCurrentFocus"))
subprocess.run([ADB, "-s", D, "pull", DIR + "/logs.json", LOCAL], capture_output=True)
try:
    data = json.load(open(LOCAL, encoding='utf-8'))
except Exception as e:
    data = []
    print('LOGPARSE_FAIL', e)
print('LOGENTRIES', len(data))
errs = [e for e in data if str(e.get('t','')).upper() == 'ERROR']
print('ERRORS', len(errs))
for e in errs[-5:]:
    ts = datetime.datetime.fromtimestamp(e.get('l',0)/1000).strftime('%m-%d %H:%M:%S')
    print('ERR', ts, str(e.get('m',''))[:160])
last = data[-1] if data else {}
print('LASTENTRY', datetime.datetime.fromtimestamp(last.get('l',0)/1000).strftime('%m-%d %H:%M:%S'), str(last.get('m',''))[:120])
