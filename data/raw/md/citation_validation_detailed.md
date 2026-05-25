# Citation Validation in RAG Systems

Citation validation is the process of checking whether the evidence references in an answer are real and useful. A weak RAG system may generate a fluent response and then attach fabricated document identifiers. A stronger system verifies that every cited doc_id and chunk_id exists in the retrieved evidence.

The quote field is also important. A citation should include a short excerpt copied from the supporting chunk. The output checker can verify whether that quote appears in the chunk text. This simple check does not prove full semantic support, but it prevents obvious citation fabrication.

For stronger validation, an LLM judge can compare each major answer claim against the cited evidence. It can mark a claim as supported, partially supported, or unsupported. The judge should receive the actual cited chunks, not only the answer text. Otherwise it cannot reliably evaluate groundedness.

Citation validation supports user trust. When the user can trace a claim back to a document and chunk, the system is more transparent and easier to debug. If no valid citation exists, the assistant should abstain instead of pretending to know.
