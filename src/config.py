import os
import sys
from pathlib import Path

# Monkey-patch for older Python 3.11 versions if needed by torch/transformers
if not hasattr(sys, 'get_int_max_str_digits'):
    def get_int_max_str_digits(): return 4300
    def set_int_max_str_digits(maxdigits: int) -> None: pass
    sys.get_int_max_str_digits = get_int_max_str_digits
    sys.set_int_max_str_digits = set_int_max_str_digits

# Project structure
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
DISTRACTORS_DIR = DATA_DIR / "distractors"
DUPLICATES_DIR = DATA_DIR / "duplicates"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
TRACES_DIR = OUTPUTS_DIR / "traces"
PLOTS_DIR = OUTPUTS_DIR / "plots"
EVAL_DIR = PROJECT_ROOT / "eval"

# Create directories
for d in [PROCESSED_DIR, TRACES_DIR, PLOTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# LLM Configuration
# Free/local setup: uses Ollama by default. Install Ollama and pull the model, e.g.:
#   ollama pull llama3.1:8b
# No OpenAI API key is required.
LLM_PROVIDER = "ollama"
OLLAMA_BASE_URL = "http://localhost:11434"
AGENT_MODEL = "llama3.2:3b"   # Agent model: pull with  ollama pull llama3.2:3b
JUDGE_MODEL = "qwen2.5:3b"    # Judge model: pull with  ollama pull qwen2.5:3b
# Using two different models reduces self-evaluation bias in LLM-as-a-Judge scoring.
TEMPERATURE = 0.0
USE_MOCK_LLM_FALLBACK = True

# Chunking Configuration
CHUNK_SIZE = 3500  # Approximately 800 tokens
CHUNK_OVERLAP = 500  # Approximately 120 tokens

# Retrieval Configuration
DENSE_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
RRF_K = 60
RETRIEVAL_TOP_K = 5
RERANK_TOP_K = 3
RERANKER_MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"
ABSTENTION_THRESHOLD = 0.35

# Tools Configuration
MAX_AGENT_ITERATIONS = 6
ARXIV_MAX_RESULTS = 3

# Cost Configuration (per 1M tokens)
# Set to 0.0 for local models
COST_PER_1M_INPUT_TOKENS = 0.0
COST_PER_1M_OUTPUT_TOKENS = 0.0

