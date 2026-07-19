import subprocess
import sys

print("Running AnPhuocMS.exe...")
proc = subprocess.Popen(
    ["dist/AnPhuocMS.exe", "--no-browser"],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=False
)

stdout, stderr = proc.communicate()
print("Exit code:", proc.returncode)
print("STDOUT:", stdout)
print("STDERR:", stderr)
