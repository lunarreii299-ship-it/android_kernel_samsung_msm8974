#!/usr/bin/env python3
"""Pack Odin-ready TWRP test images with the freshly built kernel.
A = new kernel + new montblanc dts (dt.img from the build); B = new kernel + stock dt.img.
Usage: pack_twrp_variants.py zImage new_dt.img outdir"""
import hashlib, os, sys, tarfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack_test_image as P
P.CMDLINE = b"console=null androidboot.hardware=qcom user_debug=31 msm_rtb.filter=0x3F androidboot.selinux=permissive"
here = os.path.dirname(os.path.abspath(__file__))
zimage, new_dt, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
rd = open(f"{here}/twrp_ramdisk.gz", "rb").read()
k = open(zimage, "rb").read()
for tag, dt in (("A_newdt", new_dt), ("B_stockdt", f"{here}/dt_stock.img")):
    img = P.bootimg(k, rd, open(dt, "rb").read())
    assert len(img) <= P.MAX_RECOVERY, (tag, len(img))
    tmp = f"{out}/recovery.img"; open(tmp, "wb").write(img)
    name = f"TWRP_W2014_{tag}.tar"
    with tarfile.open(f"{out}/{name}", "w", format=tarfile.GNU_FORMAT) as t:
        t.add(tmp, arcname="recovery.img")
    md5 = hashlib.md5(open(f"{out}/{name}", "rb").read()).hexdigest()
    with open(f"{out}/{name}", "ab") as f: f.write(f"{md5}  {name}\n".encode())
    os.rename(f"{out}/{name}", f"{out}/{name}.md5")
    print(tag, len(img), "bytes ->", f"{name}.md5")
os.remove(f"{out}/recovery.img")
