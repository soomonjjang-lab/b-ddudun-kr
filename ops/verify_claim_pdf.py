#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess, sys
ADB = r"C:\platform-tools\adb.exe"
D = "100.97.193.108:5555"
REMOTE = "/sdcard/StarLight/projects/\ubcf4\ub9ac/\ubcf4\ub9ac.js"
LOGS = "/sdcard/StarLight/projects/\ubcf4\ub9ac/logs.json"

def sh(cmd):
    p = subprocess.run([ADB, "-s", D, "shell", cmd], capture_output=True)
    return (p.stdout or b'').decode('utf-8', 'replace').strip()

print('FOCUS:', sh("dumpsys activity activities | grep -E 'ResumedActivity|mFocusedApp' | head -4"))
print('MD5:', sh("md5sum '%s'" % REMOTE))
print('ERRORCOUNT:', sh("grep -c '\\\"t\\\": \\\"ERROR\\\"' '%s'" % LOGS))
print('LASTERRORS:', sh("grep -o '\\\"m\\\": \\\"[^\\\"]*\\\"' '%s' | tail -5" % LOGS)[:600])
print('HOSTEDCOUNT:', sh("grep -c 'b.ddudun.kr/claim-forms' '%s'" % REMOTE))
