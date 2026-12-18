#!/usr/bin/env python3
"""Pack a SM-W2014 test recovery.img: new zImage + stock recovery ramdisk + QCDT of the six dtbs.

Layout values were read from the stock W2014KEUBMK2 images (see montblanc-twrp README):
base 0x0, kernel 0x8000, ramdisk 0x02000000, tags 0x01e00000, page 2048, footer SEANDROIDENFORCE.
QCDT v1: platform ids 0x7e01ff01/0xb901ff01/0xba01ff01 x variant (hardware rev) 0..5, same as stock.
"""
import hashlib, struct, sys, tarfile, os

PAGE = 2048
CMDLINE = b"console=null androidboot.hardware=qcom user_debug=31 msm_rtb.filter=0x3F"
PLATFORMS = (0x7e01ff01, 0xb901ff01, 0xba01ff01)
MAX_RECOVERY = 13631488

def pad(b, n=PAGE):
    return b + b"\0" * (-len(b) % n)

def qcdt(dtbs):
    blobs = [pad(open(p, "rb").read()) for p in dtbs]
    n = len(PLATFORMS) * len(blobs)
    off = pad(b"\0" * (12 + 20 * n))
    offs, pos = [], len(off)
    for b in blobs:
        offs.append(pos); pos += len(b)
    head = struct.pack("<4sII", b"QCDT", 1, n)
    for plat in PLATFORMS:
        for rev, b in enumerate(blobs):
            head += struct.pack("<5I", plat, rev, 0, offs[rev], len(b))
    return pad(head) + b"".join(blobs)

def bootimg(kernel, ramdisk, dt):
    hdr = struct.pack("<8s10I16s512s32s", b"ANDROID!", len(kernel), 0x8000, len(ramdisk), 0x02000000,
                      0, 0, 0x01e00000, PAGE, len(dt), 0, b"", CMDLINE, b"")
    sha = hashlib.sha1(kernel + ramdisk + dt).digest()
    hdr = hdr[:576] + sha + b"\0" * (PAGE - 576 - len(sha))
    return hdr + pad(kernel) + pad(ramdisk) + pad(dt) + b"SEANDROIDENFORCE"

if __name__ == "__main__":
    zimage, ramdisk, outdir, *dtbs = sys.argv[1:]
    assert len(dtbs) == 6, "need r00..r05 dtbs in order"
    dt = qcdt(dtbs)
    img = bootimg(open(zimage, "rb").read(), open(ramdisk, "rb").read(), dt)
    print("recovery.img bytes:", len(img), "limit", MAX_RECOVERY)
    assert len(img) <= MAX_RECOVERY, "too big for the recovery partition"
    os.makedirs(outdir, exist_ok=True)
    open(f"{outdir}/dt.img", "wb").write(dt)
    open(f"{outdir}/recovery.img", "wb").write(img)
    tar = f"{outdir}/recovery-montblanc-test.tar"
    with tarfile.open(tar, "w", format=tarfile.GNU_FORMAT) as t:
        t.add(f"{outdir}/recovery.img", arcname="recovery.img")
    md5 = hashlib.md5(open(tar, "rb").read()).hexdigest()
    with open(tar, "ab") as f:
        f.write(f"{md5}  recovery-montblanc-test.tar\n".encode())
    os.rename(tar, tar + ".md5")
    print("wrote", tar + ".md5")
