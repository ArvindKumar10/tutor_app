"""
loading model 2,3 time , fix it.
"""
from src.common.display import create_progress_v1 
from src.embedding.chroma_db import init_chroma_collection
from src.embedding.embedding_models import load_embedding_model
from FlagEmbedding import BGEM3FlagModel
import chromadb

TEST_QUERY ="What is Small Language Model?"

display = create_progress_v1()
collection = init_chroma_collection()
model = load_embedding_model()
MAX_SEQ_LENGTH   = 512 
def query_vector_db(test_query: str =TEST_QUERY, collection: chromadb.Collection = collection, embedding_model: BGEM3FlagModel = model, max_length:int =MAX_SEQ_LENGTH ):
    query_enc = model.encode(
        [test_query], batch_size=1, max_length=max_length,
        return_dense=True, return_sparse=False, return_colbert_vecs=False
    )

    query_vec = query_enc['dense_vecs'][0].tolist()
    # Search ChromaDB
    results = collection.query(
        query_embeddings=[query_vec],
        n_results=5,
        include=["documents", "metadatas", "distances"],
    )
    docs   = results["documents"][0]
    metas  = results["metadatas"][0]
    dists  = results["distances"][0]    

    display.console.print(f"[bold]Top 5 results:[/]\n")
    for rank, (doc, meta, dist) in enumerate(zip(docs, metas, dists), 1):
        display.console.print(f"[bold cyan]Rank {rank}[/]  similarity={1-dist:.4f}")
        display.console.print(f"  PDF     : {meta['pdf_name']}")
        display.console.print(f"  Topic   : {meta['topic']}")
        display.console.print(f"  Chapter : {meta['chapter']}")
        display.console.print(f"  Section : {meta['section']}")
        display.console.print(f"  Page    : {meta['page']}")
        display.console.print(f"  Type    : {meta['chunk_type']}")
        display.console.print(f"  Text    : {doc[:300]}...")
        display.console.print()

    print("docs:",docs)
    print("metas:",metas)
    print("dists:",dists)

if __name__ == "__main__":
    query_vector_db()
