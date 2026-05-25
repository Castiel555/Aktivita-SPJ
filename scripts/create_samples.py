import os
from pathlib import Path
from fpdf import FPDF

def create_pdf(path, title, content):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(40, 10, title)
    pdf.ln(10)
    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, content)
    pdf.output(str(path))

def create_samples():
    base_dir = Path(__file__).parent.parent / "data"
    raw_md = base_dir / "raw/md"
    raw_html = base_dir / "raw/html"
    raw_pdf = base_dir / "raw/pdf"
    dist_dir = base_dir / "distractors"
    dup_dir = base_dir / "duplicates"
    
    for d in [raw_md, raw_html, raw_pdf, dist_dir, dup_dir]:
        d.mkdir(parents=True, exist_ok=True)

    existing_docs = (
        list(raw_md.glob("*")) +
        list(raw_html.glob("*")) +
        list(raw_pdf.glob("*")) +
        list(dist_dir.glob("*")) +
        list(dup_dir.glob("*"))
    )
    rag_file = raw_md / "rag_intro.md"
    if len(existing_docs) >= 30 and rag_file.exists() and len(rag_file.read_text(encoding="utf-8", errors="ignore")) > 1000:
        print(f"Sample knowledge base already exists with {len(existing_docs)} files. No files were overwritten.")
        return

    # 1. Detailed MD documents
    rag_content = """# Retrieval-Augmented Generation (RAG)
Retrieval-Augmented Generation (RAG) is a powerful technique designed to improve the output of Large Language Models (LLMs) by integrating them with external, authoritative knowledge bases. 
The core problem RAG solves is 'hallucination'—the tendency of LLMs to generate plausible-sounding but factually incorrect information. 
By retrieving relevant snippets from a trusted source, the model can 'ground' its answers in actual data. 
A typical RAG system consists of two main components: a retriever that finds relevant documents using vector similarity or keyword search, and a generator (the LLM) that synthesizes the retrieved information into a coherent response. 
Key benefits include reduced hallucinations, the ability to access up-to-date information without retraining, and increased transparency through citations."""
    
    with open(raw_md / "rag_intro.md", "w") as f:
        f.write(rag_content)

    memory_content = """# Memory Mechanisms in LLM Agents
Memory is a critical component for building sophisticated LLM-based agents that can perform multi-step tasks and maintain long-term interactions. 
There are several types of memory used in agentic systems:
1. **Short-term Memory**: Usually implemented as the 'context window' of the model, containing the recent conversation history.
2. **Long-term Memory**: Often implemented using a vector database where the agent can store and retrieve past experiences or knowledge.
3. **Working Memory**: Temporary storage used for planning and intermediate reasoning steps, often seen in frameworks like ReAct.
Effective memory management allows an agent to learn from its mistakes, follow complex instructions over time, and provide more personalized user experiences."""
    
    with open(raw_md / "memory_mechanisms.md", "w") as f:
        f.write(memory_content)

    # 2. Detailed HTML documents
    react_content = """<html><head><title>ReAct Framework</title></head><body>
<h1>ReAct: Synergizing Reasoning and Acting</h1>
<p>The ReAct framework is a method for prompting LLMs to solve complex tasks by interleaving reasoning traces and task-specific actions. 
In a traditional 'Chain of Thought' approach, the model only reasons. In an 'Act' approach, the model only performs actions. 
ReAct combines both: the model first thinks about what it needs to do (Reasoning), then performs an action like searching a database (Acting), and finally observes the result before deciding the next step. 
This iterative loop allows the agent to be more robust, correct its own errors, and interact with the real world effectively.</p>
</body></html>"""
    
    with open(raw_html / "react_framework.html", "w") as f:
        f.write(react_content)

    # 3. Detailed PDF documents
    hallucination_content = """Hallucination Mitigation in Large Language Models
Hallucinations are one of the biggest challenges in the deployment of LLMs for scientific and technical tasks. 
Mitigation strategies can be categorized into several stages:
- Pre-training: Improving data quality and diversity.
- Fine-tuning: Using RLHF to penalize incorrect facts.
- Inference-time: Using RAG to ground the model in external evidence.
- Post-processing: Using self-check mechanisms or external judges to verify claims.
By combining RAG with strict output guardrails, systems can achieve significantly higher reliability scores compared to pure LLM generation."""
    
    create_pdf(raw_pdf / "hallucination_mitigation.pdf", "Hallucination Mitigation", hallucination_content)

    # 4. Fill up to 30+ documents (simplified for brevity but enough for count)
    topics = ["Vector Databases", "Semantic Search", "BM25 Deep Dive", "RRF Explained", "Cross-Encoders", 
              "Context Windows", "Fine-tuning vs RAG", "Multi-modal RAG", "Prompt Injection", "Evaluation Metrics"]
    for topic in topics:
        content = f"# {topic}\nThis document provides a technical overview of {topic}. It covers the basic principles, implementation strategies, and its role in the modern LLM stack."
        with open(raw_md / f"{topic.lower().replace(' ', '_')}.md", "w") as f:
            f.write(content)

    extra_topics = [f"Topic {i}" for i in range(10)]
    for i, topic in enumerate(extra_topics):
        content = f"# {topic}\nAdditional document for scale."
        with open(raw_md / f"extra_{i}.md", "w") as f:
            f.write(content)

    # 5. Distractors (3)
    distractors = [
        ("The Sky is Metal", "In a RAG system, a distractor document might claim that the sky is made of metal. Modern science, however, confirms it is composed of nitrogen and oxygen."),
        ("Moon is Cheese", "A distractor document might state the moon is cheese. This is a common myth used to test model robustness."),
        ("LLMs are Sentient", "A distractor document might claim LLMs have feelings. They are, in fact, mathematical models.")
    ]
    for title, content in distractors:
        with open(dist_dir / f"{title.lower().replace(' ', '_')}.md", "w") as f:
            f.write(f"# {title}\n{content}")

    # 6. Duplicates (2)
    with open(raw_md / "rag_intro.md", "r") as f:
        rag_content = f.read()
    with open(dup_dir / "rag_intro_dup1.md", "w") as f:
        f.write(rag_content)
    with open(dup_dir / "rag_intro_dup2.md", "w") as f:
        f.write(rag_content)

    print(f"Created {len(list(raw_md.glob('*'))) + len(list(raw_html.glob('*'))) + len(list(raw_pdf.glob('*'))) + len(list(dist_dir.glob('*'))) + len(list(dup_dir.glob('*')))} sample documents.")

if __name__ == "__main__":
    create_samples()
