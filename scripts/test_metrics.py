import sys
import os
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import json
import pickle
from src.agent import Agent
from src.tools import Tools
from src.hybrid_retriever import HybridRetriever
from src.judge import Judge
from src.evaluation import Evaluator
from src.schemas import EvalQuestion
from src.config import AGENT_MODEL, JUDGE_MODEL

def test():
    print("Loading index...")
    with open('data/processed/bm25.pkl', 'rb') as f:
        bm25 = pickle.load(f)
    with open('data/processed/dense.pkl', 'rb') as f:
        dense = pickle.load(f)
    
    hybrid = HybridRetriever(bm25, dense)
    tools = Tools(hybrid)
    agent = Agent(tools, AGENT_MODEL)
    judge = Judge(JUDGE_MODEL)
    evaluator = Evaluator(judge)
    
    q = EvalQuestion(
        id="T1",
        question="What is RAG?",
        type="factual",
        expected_behavior="Explain RAG",
        expected_answer_keywords=["retrieval"],
        expected_citations=["rag_intro.md_0"],
        should_abstain=False,
        required_tools=["search_kb"]
    )
    
    print("Running evaluation...")
    results = evaluator.run_evaluation("S2", agent, [q])
    print(f"\nResults for {results[0]['system']}:")
    print(f"Cost USD: {results[0]['cost_usd']}")
    print(f"Input Tokens: {results[0]['input_tokens']}")
    print(f"Output Tokens: {results[0]['output_tokens']}")
    
    # Check trace file
    trace_dir = Path("outputs/traces")
    traces = list(trace_dir.glob("*.json"))
    if traces:
        print(f"\nTrace file created: {traces[-1].name}")
        with open(traces[-1], 'r') as f:
            trace_data = json.load(f)
            print(f"Timestamp in trace: {trace_data.get('timestamp')}")
            print(f"Retrieved chunks in trace: {len(trace_data.get('retrieved_chunk_ids', []))}")

if __name__ == "__main__":
    test()
