import pyarrow.parquet as pq, sys, os
from huggingface_hub import HfFileSystem
fs = HfFileSystem(); out = "/home/user/musica2"
for arg in sys.argv[1:]:
    i, k = map(int, arg.split(":"))
    p = f"datasets/mrfakename/cc0-music-captioned/data/train-{i:05d}-of-00591.parquet"
    with fs.open(p, "rb", block_size=4 << 20) as f:
        pf = pq.ParquetFile(f); n = 0
        for rg in range(pf.num_row_groups):
            m = pf.metadata.row_group(rg).num_rows
            if n <= k < n + m:
                t = pf.read_row_group(rg, columns=["audio", "text"]).slice(k - n, 1).to_pylist()[0]; break
            n += m
    a = t["audio"]; ext = os.path.splitext(a.get("path") or "x.mp3")[1] or ".mp3"
    open(f"{out}/c{i}_{k}{ext}", "wb").write(a["bytes"]); open(f"{out}/c{i}_{k}.txt", "w").write(f"{a.get('path')} | {t['text']}\n")
    print(i, k, a.get("path"), len(a["bytes"]), flush=True)
