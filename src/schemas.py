from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any

class Citation(BaseModel):
    doc_id: str
    chunk_id: str
    quote: str
    source_path: Optional[str] = None
    page_number: Optional[int] = None

class ToolCallRecord(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    success: bool
    observation_summary: str

class AssistantAnswer(BaseModel):
    answer: str
    citations: List[Citation] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    abstained: bool
    reasoning_trace: List[str] = Field(default_factory=list)
    tool_calls: List[ToolCallRecord] = Field(default_factory=list)

class JudgeEvaluation(BaseModel):
    faithfulness: float = Field(ge=0.0, le=1.0)
    relevance: float = Field(ge=0.0, le=1.0)
    citation_correctness: float = Field(ge=0.0, le=1.0)
    tool_correctness: float = Field(ge=0.0, le=1.0)
    abstention_correctness: float = Field(ge=0.0, le=1.0)
    overall_score: float = Field(ge=0.0, le=1.0)
    comments: str

class EvalQuestion(BaseModel):
    id: str
    question: str
    type: str
    expected_behavior: str
    expected_answer_keywords: List[str]
    expected_citations: Optional[List[str]] = None
    should_abstain: bool
    required_tools: List[str]
