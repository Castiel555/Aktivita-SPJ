import json
from .config import JUDGE_MODEL, TEMPERATURE
from .llm_client import LocalLLMClient
from .schemas import AssistantAnswer, JudgeEvaluation, EvalQuestion

class Judge:
    def __init__(self, model: str = JUDGE_MODEL):
        self.client = LocalLLMClient()
        self.model = model

    def evaluate(self, question: EvalQuestion, answer: AssistantAnswer, retrieved_chunks: list = None) -> JudgeEvaluation:
        # Prepare context for judge: mapping of chunk_ids to their actual text
        context_map = {c["chunk_id"]: c["text"] for c in (retrieved_chunks or [])}
        
        # Enrich citations with their original text for the judge
        enriched_citations = []
        for cit in answer.citations:
            cit_dict = cit.dict()
            cit_dict["original_chunk_text"] = context_map.get(cit.chunk_id, "TEXT NOT FOUND")
            enriched_citations.append(cit_dict)

        prompt = self._get_judge_prompt(question, answer, enriched_citations)
        
        try:
            data = self.client.chat_json(
                model=self.model,
                messages=[{"role": "system", "content": "You are an expert NLP evaluator. You evaluate if the answer is grounded in the provided citations."},
                          {"role": "user", "content": prompt}],
                temperature=TEMPERATURE,
            )
            return JudgeEvaluation(**data)
        except Exception as e:
            return self._heuristic_scoring(question, answer, str(e))

    def _get_judge_prompt(self, question: EvalQuestion, answer: AssistantAnswer, enriched_citations: list) -> str:
        return f"""Evaluate the following assistant response.

QUESTION: {question.question}
EXPECTED BEHAVIOR: {question.expected_behavior}
EXPECTED KEYWORDS: {question.expected_answer_keywords}
EXPECTED CITATIONS: {question.expected_citations}
SHOULD ABSTAIN: {question.should_abstain}

ASSISTANT RESPONSE:
Answer: {answer.answer}
Abstained: {answer.abstained}
Citations (with original chunk text for verification):
{json.dumps(enriched_citations, indent=2)}

Tool Calls:
{json.dumps([t.dict() for t in answer.tool_calls], indent=2)}

METRICS (0.0 to 1.0):
1. faithfulness: Is every claim in the answer supported by the 'original_chunk_text' in the citations?
2. relevance: Does the answer address the question?
3. citation_correctness: Are the citations valid, do they match the expected citations if any, and is the 'quote' actually in the 'original_chunk_text'?
4. tool_correctness: Were tools used appropriately?
5. abstention_correctness: Did the agent abstain correctly based on the 'SHOULD ABSTAIN' flag and available evidence?

Return JSON: {{ "faithfulness": ..., "relevance": ..., "citation_correctness": ..., "tool_correctness": ..., "abstention_correctness": ..., "overall_score": ..., "comments": "..." }}
"""

    def _heuristic_scoring(self, question: EvalQuestion, answer: AssistantAnswer, error: str) -> JudgeEvaluation:
        # Fallback scoring
        faithfulness = 1.0 if answer.citations and not answer.abstained else 0.5
        relevance = 1.0 if not answer.abstained else 0.0
        abstention_correctness = 1.0 if question.should_abstain == answer.abstained else 0.0
        
        overall = (faithfulness + relevance + abstention_correctness) / 3
        
        return JudgeEvaluation(
            faithfulness=faithfulness,
            relevance=relevance,
            citation_correctness=0.5,
            tool_correctness=0.5,
            abstention_correctness=abstention_correctness,
            overall_score=overall,
            comments=f"Heuristic fallback (Error: {error})"
        )
