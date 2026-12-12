import pyarrow.parquet as pq, sys, json
from huggingface_hub import HfFileSystem
from concurrent.futures import ThreadPoolExecutor
fs = HfFileSystem()
def scan(i):
    p = f"datasets/mrfakename/cc0-music-captioned/data/train-{i:05d}-of-00591.parquet"
    try:
        with fs.open(p, "rb", block_size=1 << 20) as f:
            t = pq.ParquetFile(f).read(columns=["text"]).column("text").to_pylist()
        return [(i, k, x) for k, x in enumerate(t)]
    except Exception as e:
        return [(i, -1, str(e)[:100])]
a, b = int(sys.argv[1]), int(sys.argv[2])
with ThreadPoolExecutor(8) as ex:
    for res in ex.map(scan, range(a, b)):
        for r in res: print(json.dumps(r, ensure_ascii=False), flush=True)
