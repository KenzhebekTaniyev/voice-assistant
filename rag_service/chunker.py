import os
import glob
from typing import List

def chunk_text(text: str,
               words_per_chunk: int = 400,
               overlap: int = 50) -> List[str]:
    words = text.split()
    chunks = []
    step = words_per_chunk - overlap
    for start in range(0, len(words), step):
        chunk = " ".join(words[start:start+words_per_chunk])
        chunks.append(chunk)
        if start + words_per_chunk >= len(words):
            break
    return chunks

if __name__ == "__main__":
    os.makedirs("docs/chunks", exist_ok=True)
    for path in glob.glob("docs/processed/*.txt"):
        text = open(path, "r", encoding="utf-8").read()
        basename = os.path.splitext(os.path.basename(path))[0]
        for i, chunk in enumerate(chunk_text(text)):
            out = f"docs/chunks/{basename}_chunk_{i:03d}.txt"
            with open(out, "w", encoding="utf-8") as f:
                f.write(chunk)
            print(f"wrote {out}")
