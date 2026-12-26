<p align="center">
  <img src="./assets/hero.svg" width="100%" alt="Rafael Marins Florenzano. AI systems, post-training, inference. Turning raw data into systems people trust enough to use daily, backed by preregistered evaluation. BR + IT (EU citizen), Computer Engineering 2026." />
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/rafaelmarins2003/"><img src="./assets/linkedin.svg" height="44" alt="LinkedIn" /></a>
  &nbsp;
  <a href="mailto:rafaelmarins2003@gmail.com"><img src="./assets/email.svg" height="44" alt="Email me" /></a>
</p>

<p align="center">
  <img src="./assets/production.svg" width="100%" alt="Shipped to production, in four stages. Ingest and govern: incremental connectors to S3, write-time PII anonymization, Step Functions, Airflow, dbt, RLS, Lake Formation. Semantic and RAG: MetricFlow registry, deterministic SQL, hybrid RAG on ~750K Qdrant with BGE-M3 and BM25, Neo4j, pgvector. Inference and agents: distillation, QLoRA, vLLM, local GPU llama.cpp and OCR, LangGraph, Pydantic AI, FastAPI, async Postgres, Redis. Verify and audit: pre-delivery number checks, small-group suppression, immutable per-token ledger, CDK gates, chat and BI parity." />
</p>

<p align="center">
  <a href="https://github.com/rafaelmarins2003/semantic-compression-tcc"><img src="./assets/thesis.svg" width="100%" alt="semantic-compression-tcc, B.Eng. thesis and paper. A BPMN language with 81% fewer output tokens than XML, shown beside the XML it replaces. 9.4x lower cost per valid output than frontier XML; 87.0% valid from a fine-tuned 7B against 97.8% for frontier XML, a tradeoff; QLoRA run cost $0.47." /></a>
</p>

<p align="center">
  <a href="https://github.com/rafaelmarins2003/grammar-jump-forward"><img src="./assets/jump-forward.svg" width="49%" alt="grammar-jump-forward: 1.358x end-to-end and 1.658x decode speedup on Qwen3-8B (1.122x end-to-end on 4B) by batching tokens the grammar already forces, in llama.cpp, with no draft model and 0 extra VRAM." /></a>
  <a href="https://github.com/RianMaia/quantization-ptbr"><img src="./assets/quantization.svg" width="49%" alt="quantization-ptbr: on 1M Portuguese passages in Qdrant, binary quantization drops nDCG@10 from 0.4655 to 0.0773. 323 of 768 dimensions are sign-degenerate." /></a>
</p>

- **[semantic-compression-tcc](https://github.com/rafaelmarins2003/semantic-compression-tcc)**: the deterministic transpiler passes the BPMN 2.0 XSD on 1,021 of 1,021 samples. Seven preregistered arms, 46 processes × 3 runs, paired bootstrap CIs, three model families (Qwen, Granite, MiMo).
- **[grammar-jump-forward](https://github.com/rafaelmarins2003/grammar-jump-forward)**: 5,408 of 5,408 drafted tokens accepted, p95 latency down 14.4%, plus a Rust FFI fix for llguidance. The engine lives in [llama.cpp-jf](https://github.com/rafaelmarins2003/llama.cpp-jf).
- **[quantization-ptbr](https://github.com/RianMaia/quantization-ptbr)**: with `always_ram: true`, compressing the index raised the RAM to provision above plain float32. int8 showed no detectable quality loss.

<p align="center">
  <img src="./assets/roadmap.svg" width="100%" alt="2027, down the stack. Ship research (active): thesis to peer-reviewed paper, jump-forward write-up, reproducible artifacts and evals. CUDA kernels (starting): bandwidth probe, reduction, online softmax, fused RMSNorm, Nsight. GGUF and llama.cpp (mid 2027): C++ mmap GGUF reader, Q8_0 and Q4_0 GEMV, upstream PRs. Serving and quantization (late 2027): fine-tune, quantize, eval, mismatched dual-GPU splits, TTFT, TPOT, quality curves." />
</p>

```text
langs   Python  C++  SQL  CUDA  Rust (patch)
models  PyTorch  vLLM  llama.cpp
data    dbt  Qdrant  AWS
gpus    RTX 2080 Ti + RTX 3060
school  B.Eng. Computer Engineering, UNIFOR 2026 (GIA-PSI)
```

<sub>Three inks, set in Anton and IBM Plex Mono. Every plate is printed by <a href="./press/press.py"><code>press.py</code></a> from real project data.</sub>
