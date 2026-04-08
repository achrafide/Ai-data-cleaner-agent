# # app/services/ollama.py

# import requests
# from typing import Union

# class OllamaClient:
#     def __init__(self, url: str):
#         self.url = url
    
#     def send_prompt(self, prompt: str) -> Union[str, None]:
#         """
#         Sends a prompt to the Qwen2.5-Coder-7B model and returns the response.
        
#         Args:
#             prompt (str): The prompt to send to the model.
        
#         Returns:
#             str or None: The response from the model if successful, None otherwise.
#         """
#         try:
#             payload = {
#                 "prompt": prompt
#             }
#             response = requests.post(self.url, json=payload)
#             response.raise_for_status()
#             return response.json().get("response", None)
#         except requests.exceptions.RequestException as e:
#             print(f"Error sending prompt to Ollama: {e}")
#             return None
    
#     def handle_errors(self):
#         """
#         Handles errors from the model.
#         """
#         # Placeholder for error handling logic
#         pass

# # Example usage:
# if __name__ == "__main__":
#     ollama_client = OllamaClient("http://localhost:11434")
#     response = ollama_client.send_prompt("What is the capital of France?")
#     if response:
#         print(f"Response from Qwen2.5-Coder-7B: {response}")
#     else:
#         print("Failed to receive response from Qwen2.5-Coder-7B.")
# app/services/ollama_client.py
import requests
import json
import app.utils.logger 
class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url  # Just the host
        self.model = "qwen2.5-coder:7b"
    
    def send_prompt(self, prompt: str) -> str:
        """Send prompt to Ollama generate endpoint"""
        try:
            # ✅ CORRECT: Append the endpoint
            response = requests.post(
                f"{self.base_url}/api/generate",  # ← This is the fix!
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json"  # Force JSON output for easier parsing
                },
                timeout=60
            )
            response.raise_for_status()
            return response.json().get("response", "")
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error sending prompt to Ollama: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Status: {e.response.status_code}")
                logger.error(f"Body: {e.response.text[:200]}")
            return None