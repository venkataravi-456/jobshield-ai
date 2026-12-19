# JobShield AI — Simple Submission Checklist (ELI10)

Think of your project like a **smart robot detective** that checks job messages for clues of scams.

Right now, the **robot's body (the app, backend, dashboard, tests, and starter clues)** is **100% built** inside `C:\JobShield-AI`.
What's left is **teaching the robot's brain using Adaption**, checking how much smarter it got, and **putting it online** so judges can see it!

---

## Step 1: Make a Big Practice Book (Adaption — *Invent a Dataset*)
1. Open [Adaption Platform](https://adaptionlabs.ai/app) and click **Invent a Dataset**.
2. Paste this prompt:
   > Create a high-quality multilingual instruction dataset for an Indian Recruitment Fraud Detection Assistant. Include realistic Indian scenarios: genuine job postings, fake job ads, recruitment emails, fake offer letters, registration fee scams, interview scams, work-from-home fraud, misleading salary promises, company impersonation, and legitimate hiring processes. Languages: English, Tamil, and Hindi. Each row must have: instruction, input, output (classification, risk_factors, explanation, recommendation), language (en/ta/hi), category, label. Allowed labels: GENUINE, SUSPICIOUS, HIGH_RISK, INSUFFICIENT_INFORMATION. Include borderline and negative examples. Avoid duplicates. Never invent company verification results.
3. Aim for **1,000–2,000 examples** (or whatever fits your Adaption credits).
4. **Download / export** this first dataset and save it as:
   `C:\JobShield-AI\dataset\processed\original_dataset.jsonl`

## Step 2: Polish the Practice Book (Adaption — *Adaptive Data*)
1. Inside Adaption, send that dataset into **Adaptive Data**.
2. Ask it to: remove duplicates, fix inconsistent JSON, improve Tamil & Hindi quality, balance all 4 labels (`GENUINE`, `SUSPICIOUS`, `HIGH_RISK`, `INSUFFICIENT_INFORMATION`), and keep explanations factual and non-accusatory.
3. **Download / export** the improved dataset and save it as:
   `C:\JobShield-AI\dataset\processed\adapted_dataset.jsonl`
4. Run this command to check duplicates & make sure none of your test questions leaked in:
   ```powershell
   & "C:\Users\laksh\AppData\Local\Programs\Python\Python310\python.exe" training/training_report.py
   ```
5. Take a **screenshot** of the "before vs after" improvement inside Adaption for your README and submission!

## Step 3: Train the Robot's Brain (Adaption — *AutoScientist*)
1. Go to **Adaption → AutoScientist**.
2. Pick your **improved dataset** (`adapted_dataset.jsonl`).
3. Pick a supported open-weight base model.
4. Set the goal: accurate classification across `GENUINE`, `SUSPICIOUS`, `HIGH_RISK`, `INSUFFICIENT_INFORMATION`, strong recall on scams, good handling of missing info, and English/Tamil/Hindi support.
5. Start training, wait for it to finish, and **download the trained model** (or push it to Hugging Face).

## Step 4: Take the "Before vs After" Test (Real Scores Only!)
Run these in PowerShell from `C:\JobShield-AI` (never invent numbers!):
```powershell
# Score the untrained BASE model on the unseen test set
& "C:\Users\laksh\AppData\Local\Programs\Python\Python310\python.exe" training/baseline_evaluation.py --base-model <BASE_MODEL_NAME>

# Score your ADAPTion FINE-TUNED model on the EXACT SAME test set
& "C:\Users\laksh\AppData\Local\Programs\Python\Python310\python.exe" training/evaluate_model.py --model-path <PATH_OR_HF_ID_OF_YOUR_MODEL>

# Print the final Markdown comparison table
& "C:\Users\laksh\AppData\Local\Programs\Python\Python310\python.exe" training/training_report.py
```
Copy the printed Markdown table into `docs/evaluation.md` and `README.md`.

## Step 5: Plug the Trained Brain Into Your App
1. Copy `.env.example` to `.env`.
2. Edit `.env`:
   ```env
   ENABLE_HF_MODEL=true
   LOCAL_MODEL_PATH=C:\path\to\your\downloaded\model
   # OR if hosted on Hugging Face:
   # MODEL_ID=your-username/JobShield-AI-Indian-Recruitment-Assistant
   ```
3. Restart `start_backend.bat` and `start_frontend.bat`.
4. Confirm the banner turns **green** ("Fine-Tuned Model Active").

## Step 6: Publish Your 3 Links + Submit
- **Kaggle (Dataset):** Upload `original_dataset.jsonl`, `adapted_dataset.jsonl`, and `test_dataset.jsonl` as `JobShield AI – Indian Multilingual Recruitment Fraud Dataset`. Copy the description from `docs/dataset_card.md`.
- **Hugging Face (Model):** Upload your trained model as `JobShield-AI-Indian-Recruitment-Assistant`. Copy the card from `docs/model_card.md` and include the real scores from Step 4.
- **GitHub (Code):** Push `C:\JobShield-AI` to a public repo named `jobshield-ai` (make sure `.env` and `data/*.db` are not uploaded — `.gitignore` already blocks them). Add 2–3 screenshots of your running dashboard + chat!
- **Competition Form:** Paste your **GitHub link**, **Kaggle link**, **Hugging Face link**, your **before vs after table**, and your **Adaption improvement screenshot**.
