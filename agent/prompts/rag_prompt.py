RAG_PROMPT = """
Answer ONLY using the retrieved context.

Context:

{context}

Question:

{question}

If the answer cannot be found, say:

"I couldn't find that information."
"""