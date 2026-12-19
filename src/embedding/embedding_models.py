import time
import torch
from FlagEmbedding import BGEM3FlagModel
from src.common.display import create_progress,create_progress_v1
from typing import Literal

# bge-m3 settings
EMBED_MODEL_LOCATION = "/models/bge-m3"
BATCH_SIZE       = 16   # reduce to 8 if you hit OOM on 6 GB VRAM
MAX_SEQ_LENGTH   = 512  # bge-m3 supports up to 8192, but 512 is fast and sufficient for chunks
CPU = False

display = create_progress_v1()

def load_embedding_model() -> BGEM3FlagModel:
    
    display.console.print(f"[bold]Loading model from : {EMBED_MODEL_LOCATION}...[/] (if first run may downloads ~2.3 GB)")
    t0 = time.time()
    device = available_device(CPU)
    embed_model = BGEM3FlagModel(
        EMBED_MODEL_LOCATION,
        use_fp16 = True,#(device.startswith("cuda")),
        # use_fp16 = device.strartswith("cuda") 
        device = device
    ) 
    display.console.print(f"[bold green]✓ Model loaded in {time.time()-t0:.1f}s[/]")

    return embed_model


def available_device(cpu: bool = False) -> Literal['cuda','cpu']:
    if cpu:
        device="cpu"
    else:    
        device = "cuda" if torch.cuda.is_available() else "cpu"
    display.console.print(f"[bold green]Device:[/] {device}")
    if device == "cuda":
        display.console.print(f"[bold green]GPU           :[/] {torch.cuda.get_device_name(0)}")
        display.console.print(f"[bold green]VRAM total    :[/] {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")

    return device

device = available_device()

def smoke_test_embedding(embedding_model, embedding_text: str = "Hello world"):
    pass
    test_emb = embedding_model.encode([embedding_text], batch_size=1, max_length=64)
    dim = len(test_emb["dense_vecs"][0])
    display.console.print(f"[bold green]!! Embedding dimension:[/] {dim}")

if __name__=="__main__":
    # available_device()
    # load_embedding_model()
    smoke_test_embedding(load_embedding_model())
