"""Optional local Hugging Face model adapter. It never downloads weights."""
class LocalModel:
    def __init__(self, model_dir):
        from pathlib import Path
        p = Path(model_dir)
        if not p.exists():
            raise FileNotFoundError("Local model folder does not exist.")
        from transformers import AutoTokenizer, AutoModelForCausalLM
        import torch
        self.tok = AutoTokenizer.from_pretrained(str(p), local_files_only=True)
        self.model = AutoModelForCausalLM.from_pretrained(
            str(p), local_files_only=True, torch_dtype="auto", low_cpu_mem_usage=True
        )
        self.model.eval()
    def summarize(self, source):
        prompt = ("Summarize only facts explicitly present in this document. "
                  "Do not infer. If unclear, say so.\\nDOCUMENT:\\n" + source[:7000] +
                  "\\nSUMMARY:")
        inputs = self.tok(prompt, return_tensors="pt", truncation=True, max_length=4096)
        output = self.model.generate(**inputs, max_new_tokens=180, do_sample=False)
        return self.tok.decode(output[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
