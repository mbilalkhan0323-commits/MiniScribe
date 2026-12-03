
# MiniScribe — Cost Report

## 1. Model Costs

MiniScribe local Ollama models use karta hai:

- Qwen 2.5 1.5B — SOAP note extraction
- nomic-embed-text — Semantic embeddings

Dono models local machine par run hote hain.

**Direct API Cost: $0**

Project kisi paid cloud LLM API ko call nahi karta. Isliye model API usage ki direct fee nahi hai.

## 2. Token Usage

SOAP extraction ke test runs mein token usage record ki gayi.

Example:
- Input tokens: 724
- Output tokens: 55

Actual token usage transcript aur prompt ke hisaab se change hoti hai.

## 3. Embedding Costs

ICD-10 retrieval ke liye:

- Dataset embeddings index build hone ke waqt generate hoti hain.
- Query embedding har search ke waqt generate hoti hai.
- Embeddings local Ollama model se generate hoti hain.

Inki koi separate API fee nahi hai.

## 4. Infrastructure Costs

Local execution ke bawajood kuch resources use hote hain:

- Computer hardware
- Electricity
- RAM and CPU resources
- Disk storage

In resources ki actual monetary cost measure nahi ki gayi.

## 5. Cost Limitations

- Electricity consumption measure nahi ki gayi.
- Hardware depreciation calculate nahi ki gayi.
- No cloud hosting cost included.
- No paid API cost included.

## 6. Conclusion

MiniScribe ka current prototype local models use karta hai, isliye direct cloud model API cost zero hai.

Lekin local hardware aur electricity ki cost zero nahi samajhni chahiye. Unki actual cost measure nahi ki gayi.
