# Rafael Marins Florenzano

**AI Systems Engineer · Small-Model Specialization, Inference & Evaluation**

Fortaleza, Brazil *(relocating to Portugal in 2027)* · Brazilian & Italian (EU) citizen · [LinkedIn](https://www.linkedin.com/in/rafaelmarins2003/) · [Email](mailto:rafaelmarins2003@gmail.com)

---

I build production AI and data systems end to end: ingestion, governed semantic layers, hybrid retrieval, multi-tenant backends, small-model distillation, and local inference. I evaluate engineering tradeoffs with preregistered protocols and report negative results as measured.

The through-line: turning raw data into systems people trust enough to use daily.

---

## Selected Public Work

### [semantic-compression-tcc](https://github.com/rafaelmarins2003/semantic-compression-tcc) · B.Eng. Thesis *(paper in preparation)*
Evaluated whether generating a compact BPMN 2.0 DSL expanded by a deterministic transpiler (**1,021 / 1,021** valid against the official XSD, **81% fewer output tokens** than raw XML) outperforms direct XML generation from frontier models.
- **Setup:** Two-stage distilled training pairs filtered by exact process reconstruction (768/772), split by source document, and checked for 8-gram leakage; QLoRA (`NF4`, `r=16`) fine-tune of `Qwen2.5-Coder-7B` in 61 min on a rented A40 (**$0.47**). Evaluated across 7 preregistered arms (46 processes × 3 runs) with paired bootstrap CIs and a perturbation-validated LLM judge (343 cases).
- **Result:** The tuned 7B matched the prompted frontier model on the DSL (**87.0%** validity; replicated at **82.6%** on Granite 4.1 8B and **84.8%** on MiMo-7B-RL) at **9.4× lower cost per valid output** than direct frontier XML, while remaining less valid than direct XML (**97.8%**): a cost/quality tradeoff, not a drop-in replacement.

### [grammar-jump-forward](https://github.com/rafaelmarins2003/grammar-jump-forward) & [llama.cpp-jf](https://github.com/rafaelmarins2003/llama.cpp-jf) · C++, Rust, Python
Added a `--spec-type grammar` speculative-decoding draft proposer to `llama.cpp` that batches `llguidance`-forced tokens for single-pass target-model verification without an auxiliary model, with C++ unit tests and a Rust buffer-bounds fix in `llguidance`.
- **Result:** Paired benchmark on 200 frozen prompts / 800 requests (RTX 2080 Ti, `Q4_K_M`) measured **1.358× end-to-end** [95% CI: 1.331–1.396] and **1.658× decode-only** on `Qwen3-8B`, and **1.122×** on `Qwen3-4B`.
- **Decision:** Stopped cleanly and published as a negative result: missed both the preregistered **1.40×** speedup target and the output-preservation criterion (4/198 and 5/200 parsed-output divergences).

### [quantization-ptbr](https://github.com/RianMaia/quantization-ptbr) *(with Rian Maia)* · Python, Qdrant
1M-passage Brazilian Portuguese retrieval benchmark (Quati) comparing `float32`, `int8`, and `binary` quantization in Qdrant with frozen embedding envelopes, explicit memory contracts, and reproducible manifests.
- **Result:** Diagnosed why binary quantization collapses (`nDCG@10`: **0.4655 → 0.0773**, with 323 of 768 dimensions sign-degenerate, leaving 42.3% of the bit budget) and showed that under `always_ram: true`, compression increased provisioned memory across every quantized arm relative to `float32`.

---

## What I Build in Production

- **Governed AI over semantic layers:** Architected an enterprise HR assistant in Microsoft Teams alongside Amazon QuickSight dashboards where the LLM never writes SQL and never sees raw data. Tool calls validate against a versioned `dbt` / MetricFlow registry, SQL compiles deterministically on Athena, user identity (Entra ID / IAM Identity Center) is enforced once in AWS Lake Formation (deny-by-default), PII is pseudonymized at write time (incremental Python connectors → S3 raw zone, Step Functions), small groups are suppressed, cited numbers are verified before delivery, and AWS CDK deployment gates test permissions, anonymization, and chat-vs-dashboard parity.
- **Small-model distillation & local inference:** Fine-tuned `Qwen2.5-7B` (QLoRA) on a month of production frontier-LLM outputs to replace the frontier call in parallel-retrieval query expansion, served locally via `vLLM`. Built a local metadata-extraction layer on a single 24 GB GPU combining a quantized `Qwen3.6-35B-A3B` multi-agent pipeline (`LangGraph`) with a quantized local OCR model.
- **Hybrid retrieval & analytical data platforms:** Production hybrid RAG over large technical PDF corpora (~750K vectors in `Qdrant` with `BGE-M3` dense + `BM25` + reranking; `pgvector`; `Neo4j` GraphRAG) across managed APIs and fully self-hosted stacks, plus multi-tenant analytical warehouses (`dbt`, `ClickHouse`, `Airflow`, `Airbyte`) with text-to-SQL agents.
- **Multi-tenant AI backends & architecture:** `FastAPI`, async `SQLAlchemy`, `PostgreSQL` with Row-Level Security, `Redis`, provider-neutral model routing (`Pydantic AI`), per-token usage metering on an immutable ledger with idempotent paid calls, and least-privilege AWS/GCP infrastructure with audit trails that reconstruct why a specific user saw a specific number. Architectural decisions ship with explicit build-vs-buy, self-hosted-vs-managed, risk, and fallback tradeoffs.

---

## 2027 Focus

Moving deeper into the inference stack with hand-written, profiler-driven work while shipping completed research:

- **Research & technical writing:** Submitting a peer-reviewed paper derived from the B.Eng. thesis and publishing the `grammar-jump-forward` negative-result write-up.
- **CUDA & memory-bound LLM kernels:** Measuring hardware bandwidth baselines, building a reusable CUDA-event benchmark harness, and writing memory-bound kernels (reductions, online softmax, fused RMSNorm) profiled with Nsight Compute across Turing (`RTX 2080 Ti`) and Ampere (`RTX 3060`).
- **Quantized GEMV & `llama.cpp`:** Building an `mmap` GGUF reader and hand-written quantized GEMV kernels (`Q8_0` / `dp4a`, `Q4_0`) benchmarked against `llama.cpp`, paired with upstream C++/CUDA contributions.
- **Post-training × quantization:** Measuring quality, latency, and VRAM tradeoffs for quantized fine-tuned small models and heterogeneous multi-GPU serving.

---

## Stack & Background

- **Inference & Low-Level:** `llama.cpp` (C++), `vLLM`, CUDA *(active focus)*, constrained & speculative decoding, quantization (`GGUF`, `NF4`, `int8`, `binary`), `Rust` *(patch-level)*
- **Post-Training & Evaluation:** SFT, `LoRA` / `QLoRA`, teacher distillation, `PyTorch`, `Transformers`, `PEFT`, preregistered protocols, paired bootstrap CIs, perturbation-validated judges, failure analysis
- **AI Systems & Backend:** `Python`, `FastAPI`, `Pydantic AI`, `LangGraph`, `PostgreSQL` (RLS, `pgvector`), `Redis`, `Qdrant`, `Neo4j`, `Docker`, `AWS` (`CDK`, `Athena`, `Lake Formation`, `Bedrock`, `Step Functions`, `Lambda`), `GCP`
- **Data & Semantic Layer:** `SQL`, `dbt`, `MetricFlow`, `ClickHouse`, `Airflow`, `Airbyte`, `QuickSight`
- **Education:** B.Eng. in Computer Engineering, UNIFOR (2026; coursework and thesis completed, GIA-PSI research group). Former Huawei Certified Instructor & TA in AI, 5G, and cloud computing.
