# Model Card — JobShield AI

## Model Status
- **Local app state:** Runs in **explicit Demo Mode** (`demo_rule_based`) until exported checkpoint weights are connected via `.env` (`ENABLE_HF_MODEL=true`).
- **Adaption AutoScientist run (COMPLETED — `Success`):**
  - **Trained model name:** `adaption_gemma_3_4b_pt_indian_job_fraud_detecti_eb3ee7d5`
  - **Published Hugging Face repo (272 MB):** https://huggingface.co/Venkat456/adaption_indian_job_fraud_detection (`adapter_model.safetensors` 238 MB, `adapter_config.json`, `tokenizer.json`, `trainer_state.json`, `training-metrics.png`, `win-rates.png`)
  - **Base model:** `google/gemma-3-4b-pt` (4B parameters, instruction SFT)
  - **Algorithm:** LoRA (`r=16`, `alpha=32`, `dropout=0`, trainable modules: `k_proj, up_proj, o_proj, q_proj, down_proj, v_proj, gate_proj`)
  - **Optimization:** `lr=1e-5`, `cosine` scheduler (`min_lr_ratio=0.1`, `warmup_ratio=0.1`), `n_epochs=1`, `max_grad_norm=1`, `train_on_inputs=false`, `n_evals=5`
  - **Training data:** `indian_job_fraud_detection (augmented)` (`1,000` invented rows + `9,500` domain expansion + `9,500` diversity expansion = `20,000` total datapoints)
  - **Compute:** 1× NVIDIA H100 80GB (training + eval)
  - **Adaption AutoScientist Win Rate (real dashboard result):** Base **26** vs. Adapted **75** (dashboard badge: **`Gain: 74.5%`**)
  - **Held-out classification JSON (`dataset/evaluation/evaluation_results.json`):** Pending local run once weights are exported from Adaption.

## Intended Use
- Analyze job descriptions, recruitment emails, and offer letters for observable risk indicators.
- Support Indian job seekers in **English, Tamil, and Hindi** (fully aligned with the Adaption dataset and held-out evaluation set).
- Educate users on Indian hiring terms (CTC vs. in-hand salary, notice period, verification steps).

## Planned Roadmap
- Expand Adaption dataset generation and evaluation to additional scheduled Indian languages (e.g., Telugu, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Odia, Urdu) in future versions.

## Out-of-Scope / Limitations
- **Not a legal or forensic verification tool.** Cannot confirm whether a company or recruiter is genuinely fraudulent or legitimate.
- Does not query external live registries (MCA/LinkedIn/email MX records).
- Confidence scores are returned as `null` until properly calibrated on a validation set.

## Ethical Considerations & Safety
- Uses cautious, evidence-based phrasing ("risk indicators detected", "verify independently").
- Includes explicit `INSUFFICIENT_INFORMATION` class to avoid over-flagging normal messages.
- Includes prompt-injection detection to resist instruction-override attempts.
