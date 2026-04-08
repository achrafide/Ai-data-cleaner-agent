# main.py

import pandas as pd
from app.utils.logger import setup_logging, log_action, log_error
from app.agent.loop import run_agent
import logging

INPUT_PATH = "data/input/dataset_001.csv"
OUTPUT_PATH = "data/output/cleaned_dataset_001.csv"


def main():
    try:
        # 🔧 Setup logging
        setup_logging()
        log_action("START", "Agent execution started", {})

        # 📥 Load dataset
        df = pd.read_csv(INPUT_PATH)
        log_action("LOAD", f"Dataset loaded from {INPUT_PATH}", {
            "shape": df.shape,
            "columns": df.columns.tolist()
        })

        # 🤖 Run agent loop (THIS is the core)
        cleaned_df = run_agent(df, max_iterations=8)

        # 💾 Save result
        cleaned_df.to_csv(OUTPUT_PATH, index=False)
        log_action("SAVE", f"Cleaned dataset saved to {OUTPUT_PATH}", {
            "final_shape": cleaned_df.shape
        })

        print("✅ Agent completed successfully")
        print(f"📁 Output saved to: {OUTPUT_PATH}")

    except Exception as e:
        log_error({"step": "MAIN"}, str(e))
        print("❌ Error during execution:", str(e))


if __name__ == "__main__":
    main()