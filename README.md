# Cricket Laws

Double-click start.cmd and open http://127.0.0.1:8787 when ready. Keep the window open. Ctrl+C stops the service. The first question can take a minute on CPU.

Ask across all formats or name one in your question. The chat keeps messages until you reload or start a new chat. Short follow-ups can use the previous answered question. The source library contains the supplied 2025 ICC men's playing conditions. Only searchable PDF text is indexed. Diagrams and table layouts may be lost. Check the linked page before relying on a ruling.

Python 3.13 runs the HTTP service and embeds questions via quantized BGE small English v1.5. The index uses normalized vectors and cosine similarity. Qwen2.5 1.5B Instruct Q4_K_M runs via Node 22 and selects a group of equivalent passages across formats. Common rulings use short summaries checked against numbered clauses. Other questions use passage selection. Expand View rule text for the source wording. Selection can miss exceptions or return an incomplete clause. A score below 0.66 or a model response of 0 produces no answer.

The local installation includes .venv, node_modules, models and data. To rebuild indexes after replacing a PDF of the same format, restart the service with pdftotext on PATH. The index cache checks the PDF, parser and embedding assets at startup. Run .venv\Scripts\python app.py --test for sample retrieval and answer outputs.

Model sources:
- https://huggingface.co/Xenova/bge-small-en-v1.5 (tokenizer.json and onnx/model_quantized.onnx saved as models/embed.onnx)
- https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF (qwen2.5-1.5b-instruct-q4_k_m.gguf saved as models/chat.gguf)


