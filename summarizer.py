import os
from llama_cpp import Llama
from huggingface_hub import hf_hub_download

# Constants
MODEL_DIR = "models/mistral"
MODEL_FILENAME = "mistral-7b-instruct-v0.1.Q4_K_M.gguf"
REPO_ID = "TheBloke/Mistral-7B-Instruct-v0.1-GGUF"

# Step 1: Ensure model exists
def ensure_mistral_model():
    model_path = os.path.join(MODEL_DIR, MODEL_FILENAME)
    if os.path.exists(model_path):
        print(f"[INFO] Using cached Mistral model at: {model_path}")
        return model_path

    print("[INFO] Downloading Mistral model from Hugging Face...")
    os.makedirs(MODEL_DIR, exist_ok=True)
    try:
        return hf_hub_download(
            repo_id=REPO_ID,
            filename=MODEL_FILENAME,
            local_dir=MODEL_DIR,
            local_dir_use_symlinks=False
        )
    except Exception as e:
        print(f"[ERROR] Failed to download Mistral model: {e}")
        return None

# Step 2: Load LLaMA.cpp model once
model_path = ensure_mistral_model()
llm = Llama(
    model_path=model_path,
    n_ctx=2048,
    n_threads=8,
    n_batch=64,
    verbose=False
)

# Step 3: Formatting prompt
def format_prompt(text, mode):
    instructions = {
        "short": "Give a brief summary of the following text:",
        "medium": "Summarize the following text in a few detailed paragraphs:",
        "detailed": "Provide a comprehensive and structured summary of the following text:"
    }
    return f"{instructions.get(mode, 'Summarize the following:')}\n\n{text}"

# Step 4: Call Mistral model
def summarize_with_mistral(prompt, max_tokens=512):
    output = llm(prompt=prompt, max_tokens=max_tokens, temperature=0.6, stop=["</s>"])
    return output["choices"][0]["text"].strip()

# Step 5: Text chunking
def chunk_text(text, max_words=300, overlap=50):
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = words[i:i + max_words]
        chunks.append(" ".join(chunk))
        i += max_words - overlap
    return chunks

# Step 6: Summarize function
def summarize_text(input_text):
    try:
        input_text = input_text.strip()
        if not input_text or len(input_text.split()) < 5:
            print("[WARN] Input too short for summarization.")
            return "", "", ""

        word_count = len(input_text.split())

        short_summary = summarize_with_mistral(format_prompt(input_text, "short"), max_tokens=256)
        medium_summary = summarize_with_mistral(format_prompt(input_text, "medium"), max_tokens=384)

        if word_count > 800:
            print("[INFO] Long text detected. Splitting into chunks.")
            chunks = chunk_text(input_text)
            detailed_parts = []
            for i, chunk in enumerate(chunks):
                print(f"[INFO] Summarizing chunk {i+1}/{len(chunks)}...")
                detailed_parts.append(summarize_with_mistral(format_prompt(chunk, "detailed"), max_tokens=512))
            detailed_summary = "\n\n".join(detailed_parts)
        else:
            detailed_summary = summarize_with_mistral(format_prompt(input_text, "detailed"), max_tokens=512)

        return short_summary, medium_summary, detailed_summary

    except Exception as e:
        print(f"[ERROR] Summarization failed: {e}")
        return "", "", ""