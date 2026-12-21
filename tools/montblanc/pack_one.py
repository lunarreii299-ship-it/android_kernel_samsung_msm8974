#!/usr/bin/env python3
"""Pack one Odin-ready TWRP test image: pack_one.py zImage dt.img out_dir name
Uses the working TWRP ramdisk (recompressed harder if the image would not fit the recovery partition)."""
import gzip, hashlib, os, subprocess, sys, tarfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack_test_image as P
P.CMDLINE = b"console=null androidboot.hardware=qcom user_debug=31 msm_rtb.filter=0x3F androidboot.selinux=permissive enforcing=0"
here = os.path.dirname(os.path.abspath(__file__))
zimage, dt, out, name = sys.argv[1:5]
k, d = open(zimage, "rb").read(), open(dt, "rb").read()
rd = open(f"{here}/twrp_ramdisk.gz", "rb").read()
img = P.bootimg(k, rd, d)
if len(img) > P.MAX_RECOVERY:
    raw = gzip.decompress(rd)
    rd = subprocess.run(["pigz", "-11", "-c", "-n"], input=raw, capture_output=True, check=True).stdout
    assert gzip.decompress(rd) == raw
    img = P.bootimg(k, rd, d)
print(name, "image bytes", len(img), "limit", P.MAX_RECOVERY)
assert len(img) <= P.MAX_RECOVERY, "too big for the recovery partition"
os.makedirs(out, exist_ok=True)
tmp = f"{out}/.recovery.img"; open(tmp, "wb").write(img)
tar = f"{out}/{name}.tar"
with tarfile.open(tar, "w", format=tarfile.GNU_FORMAT) as t:
    t.add(tmp, arcname="recovery.img")
os.remove(tmp)
md5 = hashlib.md5(open(tar, "rb").read()).hexdigest()
with open(tar, "ab") as f: f.write(f"{md5}  {name}.tar\n".encode())
os.rename(tar, tar + ".md5")
