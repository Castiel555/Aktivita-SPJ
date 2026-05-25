import time
import json
import pandas as pd
from typing import List, Dict, Any
from .schemas import EvalQuestion, AssistantAnswer
from .logging_utils import log_trace, estimate_tokens
from .config import COST_PER_1M_INPUT_TOKENS, COST_PER_1M_OUTPUT_TOKENS

class Evaluator:
    def __init__(self, judge):
        self.judge = judge

    def run_evaluation(self, system_name: str, system, questions: List[EvalQuestion]) -> List[Dict[str, Any]]:
        results = []
        for q in questions:
            print(f"Evaluating {system_name} on question {q.id}...")
            start_time = time.time()
            
            # Run system
            retrieved_chunks = []
            try:
                # We need to capture retrieved chunks for the judge
                # For S2 (Agent), we can't easily reach into its private state, 
                # but we can assume it logs its own tool calls or we can wrap it.
                # For this implementation, we'll assume 'system.run' might return 
                # or we can get chunks from tool calls.
                answer = system.run(q.question)
                
                # Extract chunks from tool calls for the judge
                for t in answer.tool_calls:
                    if t.tool_name == "search_kb":
                        # In a real system we'd parse the observation_summary
                        # For simplicity in this project, we'll try to reconstruct 
                        # or just pass the tool records.
                        pass
                
                # Since the agent's tool_calls contain the observation_summary (JSON of chunks)
                # we can parse them back for the judge.
                for t in answer.tool_calls:
                    if t.tool_name == "search_kb":
                        try:
                            chunks = json.loads(t.observation_summary)
                            if isinstance(chunks, list):
                                retrieved_chunks.extend(chunks)
                        except:
                            pass
                            
            except Exception as e:
                print(f"Error running system {system_name}: {e}")
                answer = AssistantAnswer(answer=f"Error: {e}", confidence=0.0, abstained=True)
                
            latency = time.time() - start_time
            
            # Judge evaluation with retrieved chunks
            eval_result = self.judge.evaluate(q, answer, retrieved_chunks)
            
            # Metrics
            input_tokens = estimate_tokens(q.question)
            output_tokens = estimate_tokens(answer.answer)
            cost_usd = ((input_tokens / 1_000_000) * COST_PER_1M_INPUT_TOKENS) + \
                       ((output_tokens / 1_000_000) * COST_PER_1M_OUTPUT_TOKENS)

            res = {
                "question_id": q.id,
                "system": system_name,
                "latency_seconds": latency,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "faithfulness": eval_result.faithfulness,
                "relevance": eval_result.relevance,
                "citation_correctness": eval_result.citation_correctness,
                "tool_correctness": eval_result.tool_correctness,
                "abstention_correctness": eval_result.abstention_correctness,
                "overall_score": eval_result.overall_score,
                "cost_usd": cost_usd
            }
            results.append(res)
            
            # Comprehensive Logging
            log_trace(q.id, system_name, {
                "timestamp": time.time(),
                "question_id": q.id,
                "system_name": system_name,
                "model": getattr(system, "model", "unknown"),
                "input_question": q.question,
                "retrieved_chunk_ids": [c.get("chunk_id") for c in retrieved_chunks],
                "tool_calls": [t.dict() for t in answer.tool_calls],
                "final_json_answer": answer.dict(),
                "judge_scores": eval_result.dict(),
                "latency": latency,
                "token_estimates": {
                    "input": res["input_tokens"],
                    "output": res["output_tokens"]
                },
                "errors": [] # Add errors if any
            })
            
        return results
