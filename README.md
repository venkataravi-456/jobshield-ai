# JobShield AI

**India's Multilingual Recruitment Intelligence Assistant**  
*Don't just find a job. Verify it before you trust it.*

JobShield AI helps Indian job seekers analyze job descriptions, recruitment emails, and offer letters in **English, Tamil (தமிழ்), and Hindi (हिन्दी)**. It identifies observable risk indicators, handles insufficient information honestly, answers career questions (CTC vs. in-hand salary, verification checklists, recruiter checks), and never claims confirmed fraud without independent evidence.

Built for the **Adaption Adaptive Intelligence Challenge** with a clean integration path for **Adaption Invent a Dataset → Adaptive Data → AutoScientist**.

- **GitHub:** https://github.com/venkataravi-456/jobshield-ai
- **Kaggle Dataset:** https://www.kaggle.com/datasets/venkata1045301/jobshield-ai-indian-recruitment-fraud-dataset
- **Hugging Face Model (Trained Weights, 272 MB):** https://huggingface.co/Venkat456/adaption_indian_job_fraud_detection *(PEFT LoRA adapter: `adapter_model.safetensors` + `training-metrics.png` + `win-rates.png`)*

## Real Adaption AutoScientist Model Results (`Measure` Dashboard)

| Metric | Base (`google/gemma-3-4b-pt`) | Adapted (`AutoScientist` LoRA) | Dashboard Gain |
|---|---:|---:|---:|
| **AutoScientist Win Rate (on dataset)** | **26** | **75** | **`Gain: 74.5%`** |

*(Exact values reported by Adaption AutoScientist dashboard for run `adaption_gemma_3_4b_pt_indian_job_fraud_detecti_eb3ee7d5`.)*

## Real Adaption Dataset Improvement (Local Audit + `Measure` Dashboard)

| Metric | Original (`Invented`) | Augmented (`Adaptive Data`) | Change |
|---|---:|---:|---:|
| Rows (`unique` / `duplicates`) | `1,000` (`1,000` / `0`) | `20,000` (`19,754` / `246`) | **`+19,000 (20×)`** |
| Avg prompt length (local audit) | `72.5 words` | `194.3 words` | **`+168.0%`** |
| Avg completion length (local audit) | `122.1 words` | `523.4 words` | **`+328.7%`** |
| Rows with `reasoning_trace` | `0` | **`11,719` (`58.6%`)** | Added |
| Overlap vs. held-out test set | `0` | **`0`** | Zero leakage |
| Script-detected languages | `en: 861` · `hi: 76` · `ta: 63` | `en: 19,253` · `hi: 677` · `ta: 70` | See [dataset_card.md](docs/dataset_card.md) |

---

## Important Integrity Notice

- When no fine-tuned Hugging Face / Adaption model checkpoint is configured, the app runs in **explicit Demo Mode** (`model_mode: "demo_rule_based"`, `is_trained_model: false`, `confidence: null`).
- A prominent banner in the UI and `mode_notice` in API responses clearly distinguish demo fallback predictions from a fine-tuned model.
- Evaluation metrics are **never fabricated** — `dataset/evaluation/evaluation_results.json` stays `not_evaluated` until you execute the evaluation scripts.
- All included seed and test examples are clearly labeled as **synthetic** (`source: synthetic_seed` / `synthetic_heldout`).

---

## Quick Start (Windows / Local)

```powershell
# 1. Create and activate virtual environment (optional if packages already installed)
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 2. Copy environment template
copy .env.example .env

# 3. Start FastAPI backend (Terminal 1)
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload

# 4. Start Streamlit frontend (Terminal 2)
streamlit run frontend/app.py --server.port 8501
```

Open:
- Frontend UI: http://localhost:8501
- Backend Swagger Docs: http://127.0.0.1:8000/docs

### Run Tests & Baseline Evaluation

```powershell
pytest -v
python training/baseline_evaluation.py
python training/training_report.py
```

### Run with Docker

```powershell
docker compose up --build
```

---

## Architecture & Project Structure

```
JobShield-AI/
├── backend/          # FastAPI API, modular analyzers, risk engine, model loader
├── frontend/         # Streamlit SaaS dashboard & multilingual chat UI
├── dataset/          # Seed dataset, processed exports, held-out test set & eval JSON
├── training/         # Dataset audit, leakage check, baseline & fine-tuned eval scripts
├── tests/            # Pytest suite (API, classifier, chatbot, multilingual, adversarial)
├── docs/             # Architecture, Adaption workflow, dataset/model cards, evaluation, deploy
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Documentation

- [Architecture](docs/architecture.md)
- [Adaption Workflow (Invent a Dataset → Adaptive Data → AutoScientist)](docs/adaption_workflow.md)
- [Dataset Card](docs/dataset_card.md)
- [Model Card](docs/model_card.md)
- [Evaluation Guide](docs/evaluation.md)
- [Deployment Guide](docs/deployment.md)

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Health check + active `model_mode` |
| `GET` | `/model/info` | Model configuration, labels, languages, evaluation status |
| `GET` | `/metrics` | Live session stats + real evaluation JSON artifact |
| `POST` | `/analyze/job` | Analyze job description text |
| `POST` | `/analyze/email` | Analyze recruitment email (body, sender, subject) |
| `POST` | `/analyze/offer` | Analyze offer letter + extract key fields |
| `POST` | `/chat` | Multilingual recruitment & career assistant |
| `GET` / `DELETE` | `/history` | View or clear session analysis history |
| `POST` | `/upload/extract` | Safe `.txt`/`.md`/`.pdf` text extraction (max 2 MB) |

## Plugging In Your Trained Model

After training in Adaption AutoScientist and downloading or publishing to Hugging Face:

1. Install optional ML packages (`torch`, `transformers`, `accelerate`, `peft`, `sentencepiece`).
2. Update `.env`:
   ```env
   ENABLE_HF_MODEL=true
   LOCAL_MODEL_PATH=C:/path/to/checkpoint
   # or:
   # MODEL_ID=your-username/JobShield-AI-Indian-Recruitment-Assistant
   ```
3. Restart FastAPI and verify `GET /model/info` shows `"model_mode": "fine_tuned_hf"`.
4. Run `python training/evaluate_model.py --model-path <path-or-hf-id>` to record real metrics.

## License

MIT License (update before publishing if you choose a different license).
