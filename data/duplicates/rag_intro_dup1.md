# Retrieval-Augmented Generation (RAG)
Retrieval-Augmented Generation (RAG) is a powerful technique designed to improve the output of Large Language Models (LLMs) by integrating them with external, authoritative knowledge bases. 
The core problem RAG solves is 'hallucination'—the tendency of LLMs to generate plausible-sounding but factually incorrect information. 
By retrieving relevant snippets from a trusted source, the model can 'ground' its answers in actual data. 
A typical RAG system consists of two main components: a retriever that finds relevant documents using vector similarity or keyword search, and a generator (the LLM) that synthesizes the retrieved information into a coherent response. 
Key benefits include reduced hallucinations, the ability to access up-to-date information without retraining, and increased transparency through citations.