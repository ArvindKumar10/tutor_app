"""
**Pipeline:** parsed_output/*.json ? Semantic Chunks ? chunks_output/*.jsonl

**What this notebook does:**
1. Loads each parsed JSON from Notebook 1(injestion module)
2. Applies **semantic chunking** ? splits text at natural boundaries (paragraph / sentence), not fixed token counts
3. Keeps headings, chapter, section, page and PDF name attached to every chunk as metadata
4. Deduplicates near-identical chunks across the entire corpus using MinHash LSH
5. Saves chunks to chunks_output/<pdf_stem>.jsonl (one chunk per line)
6. Saves a combined all_chunks.jsonl used by Notebook 3

**Why semantic chunking instead of fixed-size?**
Fixed 512-token windows slice sentences mid-thought. Semantic chunking respects paragraph breaks so each chunk is a coherent unit ? better embeddings, better retrieval
"""

import nltk
nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)

import json, re, hashlib, time
from pathlib import Path
from collections import defaultdict
import nltk
from nltk.tokenize import sent_tokenize
from datasketch import MinHash, MinHashLSH

from src.common.display import create_progress
from src.common.config import OUTPUT_DIR_TEST,OUTPUT_DIR,CHUNK_DIR_TEST



# Chunking parameters
MIN_CHUNK_CHARS    = 150   # discard chunks shorter than this (usually headings alone)
MAX_CHUNK_CHARS    = 1800  # soft ceiling ? split if a paragraph exceeds this
OVERLAP_SENTENCES  = 1     # sentences to repeat at start of next chunk for context

def split_into_sentences(text: str) -> list[str]:
    """Tokenise text into sentences using NLTK punkt."""
    return [s.strip() for s in sent_tokenize(text) if s.strip()]

def build_chunks_from_section(
    section: dict,
    pdf_name: str,
    topic: str,
    global_chunk_index: list,  # mutable counter [n]
) -> list[dict]:
    """
    Convert one parsed section into one or more chunks.
    Each chunk carries full provenance metadata.
    """
    text = section.get("text", "").strip()
    if not text:
        return []

    sentences = split_into_sentences(text)
    if not sentences:
        return []

    chunks = []
    buffer = []        # sentences in current chunk
    buffer_len = 0     # character count

    def flush_buffer(buf):
        chunk_text = " ".join(buf).strip()
        if len(chunk_text) < MIN_CHUNK_CHARS:
            return None
        global_chunk_index[0] += 1
        return {
            "chunk_id":      f"{pdf_name}__c{global_chunk_index[0]:06d}",
            "pdf_name":      pdf_name,
            "topic":         topic,
            "chapter":       section.get("chapter", ""),
            "section":       section.get("section", ""),
            "page":          section.get("page", None),
            "heading_level": section.get("heading_level", 0),
            "text":          chunk_text,
            "char_count":    len(chunk_text),
            "sentence_count":len(buf),
        }

    for sent in sentences:
        # Hard-split an extremely long single sentence
        if len(sent) > MAX_CHUNK_CHARS:
            # Flush what we have first
            if buffer:
                c = flush_buffer(buffer)
                if c:
                    chunks.append(c)
                buffer = buffer[-OVERLAP_SENTENCES:] if OVERLAP_SENTENCES else []
                buffer_len = sum(len(s) for s in buffer)
            # Split the long sentence by words
            words = sent.split()
            sub = []
            sub_len = 0
            for word in words:
                if sub_len + len(word) > MAX_CHUNK_CHARS and sub:
                    c = flush_buffer([" ".join(sub)])
                    if c:
                        chunks.append(c)
                    sub = []
                    sub_len = 0
                sub.append(word)
                sub_len += len(word) + 1
            if sub:
                buffer = [" ".join(sub)]
                buffer_len = len(buffer[0])
            continue

        # Normal sentence accumulation
        if buffer_len + len(sent) > MAX_CHUNK_CHARS and buffer:
            c = flush_buffer(buffer)
            if c:
                chunks.append(c)
            # Keep overlap
            buffer = buffer[-OVERLAP_SENTENCES:] if OVERLAP_SENTENCES else []
            buffer_len = sum(len(s) for s in buffer)

        buffer.append(sent)
        buffer_len += len(sent) + 1

    # Flush remainder
    if buffer:
        c = flush_buffer(buffer)
        if c:
            chunks.append(c)

    return chunks

# console.print("[bold green]? Chunking helpers defined[/]")
"""
## Step 4 ? Table and Callout Chunk Helpers
Tables and callouts (TIP / NOTE / WARNING) are stored as dedicated chunks with their own chunk_type label.
This lets us filter them separately during retrieval.
"""

def build_table_chunk(table: dict, pdf_name: str, topic: str, counter: list) -> dict | None:
    """Convert a parsed table into a chunk."""
    md_text = table.get("markdown", "").strip()
    if not md_text or len(md_text) < 20:
        return None
    counter[0] += 1
    return {
        "chunk_id":      f"{pdf_name}__t{counter[0]:06d}",
        "pdf_name":      pdf_name,
        "topic":         topic,
        "chapter":       table.get("chapter", ""),
        "section":       table.get("section", ""),
        "page":          table.get("page", None),
        "heading_level": 0,
        "chunk_type":    "table",
        "caption":       table.get("caption", ""),
        "text":          (f"Table: {table['caption']}\n" if table.get("caption") else "") + md_text,
        "char_count":    len(md_text),
        "sentence_count":1,
    }

def build_callout_chunk(callout: dict, pdf_name: str, topic: str, counter: list) -> dict:
    """Convert a parsed callout (TIP/NOTE/WARNING) into a chunk."""
    counter[0] += 1
    text = f"[{callout['type']}] {callout['text']}"
    return {
        "chunk_id":      f"{pdf_name}__k{counter[0]:06d}",
        "pdf_name":      pdf_name,
        "topic":         topic,
        "chapter":       "",
        "section":       "",
        "page":          None,
        "heading_level": 0,
        "chunk_type":    "callout",
        "callout_type":  callout["type"],
        "text":          text,
        "char_count":    len(text),
        "sentence_count":1,
    }

# console.print("[bold green]? Table and callout chunk helpers defined[/]")

















# class SectionChunker:
#     """Splits parsed document sections into size-bounded, overlapping text chunks."""

#     def __init__(
#         self,
#         min_chunk_chars: int = 100,
#         max_chunk_chars: int = 1000,
#         overlap_sentences: int = 1,
#     ):
#         self.min_chunk_chars = min_chunk_chars
#         self.max_chunk_chars = max_chunk_chars
#         self.overlap_sentences = overlap_sentences
#         self.global_chunk_index = 0  # Replaces the mutable [n] list  

#     @staticmethod
#     def split_into_sentence(text: str) -> list[str]:
#         """Tokenise text into sentences using NLTK punkt."""
#         return [s.strip() for s in sent_tokenize(text) if s.strip()]

#     def _create_chunk(
#         self,
#         sentences: list[str],
#         section: dict,
#         pdf_name: str,
#         topic: str,
#     ) -> dict | None:
#         """Format a list of sentences into a metadata-rich chunk dictionary."""
#         chunk_text = " ".join(sentences).strip()
#         if len(chunk_text) < self.min_chunk_chars:
#             return None

#         self.global_chunk_index += 1
#         return {
#             "chunk_id": f"{pdf_name}__c{self.global_chunk_index:06d}",
#             "pdf_name": pdf_name,
#             "topic": topic,
#             "chapter": section.get("chapter", ""),
#             "section": section.get("section", ""),
#             "page": section.get("page", None),
#             "heading_level": section.get("heading_level", 0),
#             "text": chunk_text,
#             "char_count": len(chunk_text),
#             "sentence_count": len(sentences),
#         }
    
#     def build_chunks_from_section(
#         self,
#         section: dict,
#         pdf_name: str,
#         topic: str,
#     ) -> list[dict]:
#         """Convert one parsed section into one or more chunks."""
#         text = section.get("text", "").strip()
#         if not text:
#             return []

#         sentences = self.split_into_sentences(text)
#         if not sentences:
#             return []

#         chunks = []
#         buffer = []
#         buffer_len = 0

#         for sent in sentences:
#             # Hard-split an extremely long single sentence
#             if len(sent) > self.max_chunk_chars:
#                 if buffer:
#                     chunk = self._create_chunk(buffer, section, pdf_name, topic)
#                     if chunk:
#                         chunks.append(chunk)
#                     buffer = (
#                         buffer[-self.overlap_sentences :]
#                         if self.overlap_sentences
#                         else []
#                     )
#                     buffer_len = sum(len(s) for s in buffer)

#                 # Split the long sentence by words
#                 words = sent.split()
#                 sub = []
#                 sub_len = 0
#                 for word in words:
#                     if sub_len + len(word) + 1 > self.max_chunk_chars and sub:
#                         chunk = self._create_chunk(
#                             [" ".join(sub)], section, pdf_name, topic
#                         )
#                         if chunk:
#                             chunks.append(chunk)
#                         sub = []
#                         sub_len = 0
#                     sub.append(word)
#                     sub_len += len(word) + 1
#                 if sub:
#                     chunk = self._create_chunk(
#                         [" ".join(sub)], section, pdf_name, topic
#                     )
#                     if chunk:
#                         chunks.append(chunk)
#                 continue

#             # Flush buffer if adding the next sentence exceeds max limit
#             if buffer and (buffer_len + len(sent) + 1 > self.max_chunk_chars):
#                 chunk = self._create_chunk(buffer, section, pdf_name, topic)
#                 if chunk:
#                     chunks.append(chunk)
#                 buffer = (
#                     buffer[-self.overlap_sentences :]
#                     if self.overlap_sentences
#                     else []
#                 )
#                 buffer_len = sum(len(s) for s in buffer)

#             buffer.append(sent)
#             buffer_len += len(sent) + 1

#         # Flush any remaining sentences in the buffer
#         if buffer:
#             chunk = self._create_chunk(buffer, section, pdf_name, topic)
#             if chunk:
#                 chunks.append(chunk)

#         return chunks

#     def reset_counter(self) -> None:
#         """Reset the chunk ID counter back to 0 (useful when starting a new PDF)."""
#         self.global_chunk_index = 0