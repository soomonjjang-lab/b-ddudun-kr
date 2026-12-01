#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess, time
ADB = r"C:\platform-tools\adb.exe"
D = "100.97.193.108:5555"

def sh(cmd):
    p = subprocess.run([ADB, "-s", D, "shell", cmd], capture_output=True)
    return (p.stdout or b'').decode('utf-8', 'replace').strip()

print('BEFORE:', sh("dumpsys activity activities | grep -m1 topResumedActivity"))
print('LAUNCH:', sh("monkey -p com.pickle.client -c android.intent.category.LAUNCHER 1"))
time.sleep(6)
print('AFTER:', sh("dumpsys activity activities | grep -m1 topResumedActivity"))
