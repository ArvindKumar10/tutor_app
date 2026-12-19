## Todo : Integrate with parse pipeline workflow

import json
from src.common.display import create_progress_v1
from src.common.config import OUTPUT_DIR_TEST
from collections import Counter
# 1. Fast keyword rules for common AI PDFs (runs on CPU in <1ms)
TOPIC_KEYWORDS = {
    "Small Language Models": ["small language model", "slm", "phi-", "gemma", "qwen", "tinyllama", "quantization", "gguf"],
    "Fine-Tuning & Adaptation": ["fine-tuning", "fine tuning", "lora", "qlora", "peft", "rlhf", "dpo", "sft"],
    "RAG & Knowledge Graphs": ["rag", "retrieval", "vector", "embedding", "graphrag", "knowledge graph", "chunking"],
    "AI System Design": ["system design", "interview", "architecture", "deployment", "inference", "serving", "scalability"],
    "Agents & Tool Use": ["agent", "agentic", "mcp", "tool use", "function calling", "langgraph", "workflow"],
    "LLM Fundamentals": ["transformer", "attention", "pretraining", "tokenization", "backpropagation", "neural network"],
}

def classify_by_keywords(pdf_name: str, section_titles: list[str]) -> str | None:
    """Matches filename + section headers against domain keywords."""
    searchable_text = f"{pdf_name} {' '.join(section_titles[:15])}".lower()
    
    scores = {}
    for topic, keywords in TOPIC_KEYWORDS.items():
        hits = sum(1 for kw in keywords if kw in searchable_text)
        if hits > 0:
            scores[topic] = hits

    if not scores:
        return None
    # Return the topic with the highest keyword matches
    return max(scores, key=scores.get)


def classify_with_ollama(pdf_name: str, section_titles: list[str], model: str = "qwen2.5:3b") -> str:
    """Fallback classifier using your local Ollama model on 6GB VRAM."""
    allowed_topics = list(TOPIC_KEYWORDS.keys()) + ["Computer Vision", "Multimodal", "Evaluation & Safety", "General AI"]
    prompt = (
        f"Classify this AI document into ONE topic from this exact list:\n"
        f"{', '.join(allowed_topics)}\n\n"
        f"Filename: {pdf_name}\n"
        f"Headings: {', '.join(section_titles[:12])}\n\n"
        f"Reply with ONLY the exact topic name, nothing else."
    )

    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.0, "num_predict": 15}
    }).encode("utf-8")

    try:
        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            predicted = result.get("response", "").strip().strip('"').strip(".")
            return predicted if predicted in allowed_topics else "General AI"
    except Exception:
        # Fails gracefully if Ollama isn't running
        return "General"

def detect_topic(doc_data: dict, use_llm_fallback: bool = True) -> str:
    # Keep existing topic if already manually/properly tagged
    existing = doc_data.get("topic", "General")
    if existing and existing != "General":
        return existing

    # Extract section titles (handles both list of dicts or list of strings)
    raw_sections = doc_data.get("sections", [])
    titles = [
        s.get("title","") if isinstance(s, dict) else str(s) for s in raw_sections
    ]

    # Step 1: Instant keyword match
    topic = classify_by_keywords(doc_data["pdf_name"], titles)
    if topic:
        return topic

    # Step 2: Local Ollama fallback for ambiguous filenames/headers
    if use_llm_fallback:
        return classify_with_ollama(doc_data["pdf_name"], titles)

    return "General"



def build_corpus_manifest(use_llm_fallback: bool = True):
    manifest = []
    display = create_progress_v1()
    manifest_filename = "corpus_manifest.json"

    for jf in sorted(OUTPUT_DIR_TEST.glob("*.json")):
        if jf.name == manifest_filename:
            continue
        with open(jf, encoding="utf-8") as f:
            d = json.load(f)

        resolved_topic = detect_topic(d, use_llm_fallback=use_llm_fallback)

        manifest.append({
            "json_file":     jf.name,
            "pdf_name":      d["pdf_name"],
            "topic":         resolved_topic,
            "page_count":    d["page_count"],
            "section_count": len(d["sections"]),
            "table_count":   len(d["tables"]),
            "figure_count":  len(d["figures"]),
            "callout_count": len(d["callouts"]),
            "url_count":     len(d["urls"]),
            "parsed_at":     d["parsed_at"],
        })

    manifest_path = OUTPUT_DIR_TEST / manifest_filename
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    display.console.print(f"[bold green]✓ Manifest saved:[/] {manifest_path}")
    display.console.print(f"  Total PDFs indexed: {len(manifest)}")

    topic_counts = Counter(c["topic"] for c in manifest)
    display.console.print("\n[bold]PDFs by topic:[/]")
    for topic, count in sorted(topic_counts.items()):
        display.console.print(f"  {topic:<30} {count} PDFs")


if __name__ == '__main__':
    build_corpus_manifest()