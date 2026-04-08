# 🤖 AI Data Cleaner Agent

> An autonomous AI agent that analyzes messy datasets and self-heals them using LLM reasoning.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![LLM](https://img.shields.io/badge/LLM-Qwen2.5--Coder-orange.svg)

## ✨ Features

- 🔍 **Auto-Profiling**: Detects missing values, wrong types, and duplicates
- 🧠 **AI Reasoning**: Qwen2.5-Coder decides the best fix per iteration
- 🛡️ **Safe Execution**: Pre-validated tools, no arbitrary code execution
- 📊 **Transparent Logging**: Every decision logged for auditability
- 🔁 **Self-Healing Loop**: Retries on errors, validates before exit
- 🚀 **Hybrid Architecture**: AI reasoning + rule-based pre-processing

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.10+ |
| Data | Pandas, NumPy |
| LLM | Ollama + Qwen2.5-Coder-7B |
| Architecture | Modular (agent/, tools/, utils/) |
| Logging | JSONL + Console |

## 🚀 Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/achrafide/ai-data-cleaner-agent.git
cd ai-data-cleaner-agent

# 2. Create virtual environment
python -m venv venv

# 3. Activate and install dependencies
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt

# 4. Start Ollama (local LLM server)
ollama pull qwen2.5-coder:7b
ollama serve

# 5. Run the agent
python main.py