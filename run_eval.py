import json
import pandas as pd
import matplotlib.pyplot as plt
import pickle
from pathlib import Path
from src.config import EVAL_DIR, PROCESSED_DIR, OUTPUTS_DIR, PLOTS_DIR, AGENT_MODEL
from src.schemas import EvalQuestion
from src.hybrid_retriever import HybridRetriever
from src.reranker import Reranker
from src.tools import Tools
from src.agent import Agent
from src.judge import Judge
from src.evaluation import Evaluator
from src.baselines import BaselineS0, BaselineS1

def run_eval():
    # 1. Load data
    with open(EVAL_DIR / "test_questions.json", "r") as f:
        questions_data = json.load(f)
        questions = [EvalQuestion(**q) for q in questions_data]

    # Load retrievers
    try:
        with open(PROCESSED_DIR / "bm25.pkl", "rb") as f:
            bm25 = pickle.load(f)
        with open(PROCESSED_DIR / "dense.pkl", "rb") as f:
            dense = pickle.load(f)
    except FileNotFoundError:
        print("Index files not found. Please run 'python scripts/build_index.py' first.")
        return

    # 2. Initialize Systems
    hybrid_retriever = HybridRetriever(bm25, dense)
    reranker = Reranker()
    tools = Tools(hybrid_retriever, reranker)
    
    s0 = BaselineS0(AGENT_MODEL)
    s1 = BaselineS1(AGENT_MODEL, hybrid_retriever)
    s2 = Agent(tools, AGENT_MODEL)
    
    judge = Judge()
    evaluator = Evaluator(judge)
    
    # 3. Run Evaluation
    all_results = []
    
    all_results.extend(evaluator.run_evaluation("S0", s0, questions))
    all_results.extend(evaluator.run_evaluation("S1", s1, questions))
    all_results.extend(evaluator.run_evaluation("S2", s2, questions))
    
    # 4. Save Results
    df = pd.DataFrame(all_results)
    df.to_csv(OUTPUTS_DIR / "results.csv", index=False)
    
    # Summary Table
    summary = df.groupby("system").mean(numeric_only=True).reset_index()
    summary.to_csv(OUTPUTS_DIR / "comparison_table.csv", index=False)
    
    print("\nEvaluation Summary:")
    print(summary)
    
    # 5. Plots
    plt.figure(figsize=(10, 6))
    summary.plot(x="system", y="overall_score", kind="bar", ax=plt.gca())
    plt.title("Overall Score Comparison")
    plt.ylabel("Score")
    plt.savefig(PLOTS_DIR / "comparison_overall_score.png")
    
    plt.figure(figsize=(10, 6))
    summary.plot(x="system", y="latency_seconds", kind="bar", ax=plt.gca(), color='orange')
    plt.title("Latency Comparison")
    plt.ylabel("Seconds")
    plt.savefig(PLOTS_DIR / "latency_comparison.png")
    
    print(f"\nEvaluation complete. Results saved in {OUTPUTS_DIR}")

if __name__ == "__main__":
    run_eval()
