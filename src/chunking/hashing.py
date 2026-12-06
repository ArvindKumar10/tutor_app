"""
## Step 5 ? MinHash LSH Deduplication
Many PDFs share identical or near-identical passages (e.g. the same explanation of embeddings copied across books).

**MinHash LSH** lets us detect these in O(1) per chunk ? without comparing every pair.
When a new chunk's Jaccard similarity to an existing chunk exceeds DEDUP_THRESHOLD, it is marked as a duplicate and skipped from embedding.

"""

import re
from datasketch import MinHash, MinHashLSH


# Deduplication parameters
MINHASH_NUM_PERM   = 128   # higher = more accurate, slower
DEDUP_THRESHOLD    = 0.85  # Jaccard similarity threshold to call two chunks duplicates
# ??????????????????????????????????????????????????????????????????????????

def text_to_minhash(text: str, num_perm: int = MINHASH_NUM_PERM) -> MinHash:
    """Create a MinHash signature for a text string using word shingles."""
    m = MinHash(num_perm=num_perm)
    words = re.sub(r'[^\w\s]', '', text.lower()).split()
    # 3-word shingles
    for i in range(len(words) - 2):
        shingle = " ".join(words[i:i+3])
        m.update(shingle.encode("utf-8"))
    return m


def build_lsh() -> MinHashLSH:
    return MinHashLSH(threshold=DEDUP_THRESHOLD, num_perm=MINHASH_NUM_PERM)

# console.print("[bold green]? MinHash LSH dedup helpers defined[/]")