"""Resumable multi-stream downloader for the OpenNeuro ds002739 files (used by extract.py and v2/extract_temporal.py).
A destination file of the right size is resumed: chunks that already contain data are skipped (the file is pre-allocated, so unwritten chunks are all zero). Each request has a hard socket timeout."""
import os, sys, socket, urllib.request, concurrent.futures as cf
BASE = "https://s3.amazonaws.com/openneuro.org/ds002739/"
def size(url):
    r = urllib.request.Request(url, method="HEAD"); return int(urllib.request.urlopen(r, timeout=60).headers["Content-Length"])
def fetch(url, dest, workers=16, chunk=8_000_000):
    n = size(url)
    if not (os.path.exists(dest) and os.path.getsize(dest) == n):
        with open(dest, "wb") as f: f.truncate(n)
    def done(a):
        with open(dest, "rb") as fh:
            fh.seek(a); b = fh.read(min(chunk, n - a)); return b.count(0) != len(b)
    def part(a):
        if done(a): return
        b = min(a + chunk, n) - 1
        for t in range(12):
            try:
                rq = urllib.request.Request(url, headers={"Range": f"bytes={a}-{b}"})
                d = urllib.request.urlopen(rq, timeout=30).read()
                assert len(d) == b - a + 1
                fd = os.open(dest, os.O_WRONLY); os.pwrite(fd, d, a); os.close(fd); return
            except Exception as e: err = e
        raise err
    with cf.ThreadPoolExecutor(workers) as ex: list(ex.map(part, range(0, n, chunk)))
    assert os.path.getsize(dest) == n
def get(rel, dest, **k): fetch(BASE + rel, dest, **k)
if __name__ == "__main__": get(sys.argv[1], sys.argv[2])
