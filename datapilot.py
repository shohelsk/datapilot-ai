"""Run a single DataPilot query using the verified LoRA export."""
import argparse
from pathlib import Path
from hashlib import sha256

ROOT = Path(__file__).resolve().parent / "adapter"
BASE = "Qwen/Qwen3-4B-Base"
REPO = "shohel18/adaption_data_pipeline_qa_samples"
DIGEST = "e4cfb2b917e77e2e89425fe22d7a798c06c2bd504742b837ff3116d88e57662d"
DEMO = ("A Kafka group processes 1,500 events per second while 1,200 arrive each second. "
        "The backlog is 90,000 events. How long until it clears? In 40 words or fewer, "
        "show the calculation and one reason the estimate might fail.")


def verify(path):
    digest = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(2**20), b""):
            digest.update(chunk)
    if digest.hexdigest() != DIGEST:
        raise ValueError("Adapter differs from the original DataPilot export.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="?", default=DEMO)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    weights = ROOT / "adapter_model.safetensors"
    if not weights.exists():
        from huggingface_hub import hf_hub_download
        hf_hub_download(REPO, weights.name, local_dir=str(ROOT))
    verify(weights)
    print("Verified DataPilot adapter")
    if args.verify_only:
        return
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import PeftModel
    gpu = torch.cuda.is_available()
    device = "cuda:0" if gpu else "cpu"
    dtype = torch.float32
    if gpu:
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    tok = AutoTokenizer.from_pretrained(str(ROOT), local_files_only=True)
    tok.chat_template = (ROOT / "chat_template.jinja").read_text(encoding="utf-8")
    base = AutoModelForCausalLM.from_pretrained(BASE, dtype=dtype, device_map={"": device})
    model = PeftModel.from_pretrained(base, str(ROOT), adapter_name="datapilot")
    model.set_adapter("datapilot")
    model.requires_grad_(False)
    model.eval()
    status = model.get_model_status()
    if status.enabled is not True or status.active_adapters != ["datapilot"]:
        raise RuntimeError("DataPilot is inactive")
    text = tok.apply_chat_template([{"role": "user", "content": args.question}],
                                   tokenize=False, add_generation_prompt=True)
    inputs = tok(text, return_tensors="pt", add_special_tokens=False).to(device)
    with torch.inference_mode():
        output = model.generate(**inputs, max_new_tokens=192 if gpu else 80, do_sample=False,
                                pad_token_id=tok.eos_token_id,
                                eos_token_id=[tok.eos_token_id, tok.convert_tokens_to_ids("<|im_end|>")])
    answer = tok.decode(output[0, inputs.input_ids.shape[1]:], skip_special_tokens=True).strip()
    if not answer:
        raise RuntimeError("No answer generated")
    print(answer)


if __name__ == "__main__":
    main()
