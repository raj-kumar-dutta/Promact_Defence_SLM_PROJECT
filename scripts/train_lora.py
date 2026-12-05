"""Optional LoRA fine-tuning scaffold. Requires user-supplied, licensed JSONL and suitable hardware."""
import argparse
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="Local path to an open <=3B causal LM")
    ap.add_argument("--train", required=True, help="JSONL with instruction and output fields")
    ap.add_argument("--out", default="artifacts/lora_adapter")
    args=ap.parse_args()
    try:
        from datasets import load_dataset
        from transformers import AutoTokenizer, AutoModelForCausalLM, TrainingArguments, Trainer, DataCollatorForLanguageModeling
        from peft import LoraConfig, get_peft_model, TaskType
    except ImportError as e:
        raise SystemExit("Install optional training requirements: pip install -r requirements-training.txt") from e
    tok=AutoTokenizer.from_pretrained(args.model, local_files_only=True)
    if tok.pad_token is None: tok.pad_token=tok.eos_token
    model=AutoModelForCausalLM.from_pretrained(args.model, local_files_only=True)
    cfg=LoraConfig(task_type=TaskType.CAUSAL_LM, r=8, lora_alpha=16, lora_dropout=0.05,
                   target_modules=["q_proj","v_proj"], bias="none")
    model=get_peft_model(model,cfg)
    ds=load_dataset("json",data_files=args.train,split="train")
    def encode(x):
        text=f"Instruction: {x['instruction']}\\nOutput: {x['output']}{tok.eos_token}"
        return tok(text,truncation=True,max_length=512)
    ds=ds.map(encode,remove_columns=ds.column_names)
    training=TrainingArguments(output_dir=args.out, num_train_epochs=1, per_device_train_batch_size=1,
        gradient_accumulation_steps=8, learning_rate=2e-4, logging_steps=5, save_strategy="epoch",
        report_to="none", fp16=False)
    trainer=Trainer(model=model,args=training,train_dataset=ds,
        data_collator=DataCollatorForLanguageModeling(tok,mlm=False))
    trainer.train()
    model.save_pretrained(args.out); tok.save_pretrained(args.out)
    print("Adapter saved. Evaluate on a held-out set before claiming performance.")
if __name__=="__main__": main()
