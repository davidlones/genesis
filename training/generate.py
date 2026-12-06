"""Generate and score GPT-2 continuations inside the external isolation wrapper."""
import argparse
import json
from pathlib import Path
import re
import resource
import time

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria

from prompts import PROMPTS

END = re.compile(r"(?:^|\n)END[ \t]*(?:\n|$)")


class EndLine(StoppingCriteria):
    def __init__(self, tokenizer, start):
        self.tokenizer = tokenizer
        self.start = start

    def __call__(self, input_ids, scores, **kwargs):
        tail = self.tokenizer.decode(input_ids[0, max(self.start, input_ids.shape[1] - 12):])
        return bool(END.search(tail))


def sample(model, tok, prompt, seed, budgets):
    torch.manual_seed(seed)
    history = tok.encode(prompt, verbose=False)
    all_new = []
    windows = []
    for budget in budgets:
        context = history[-(model.config.n_positions - budget):]
        ids = torch.tensor([context])
        generated = model.generate(ids, attention_mask=torch.ones_like(ids), do_sample=True,
                                   temperature=0.8, top_k=50, top_p=0.95, max_new_tokens=budget,
                                   pad_token_id=tok.eos_token_id, eos_token_id=tok.eos_token_id,
                                   stopping_criteria=[EndLine(tok, len(context))])[0, len(context):].tolist()
        all_new.extend(generated)
        history.extend(generated)
        windows.append({"context_tokens": len(context), "generated_tokens": len(generated), "budget": budget})
        if generated[-1] == tok.eos_token_id or END.search(tok.decode(all_new)):
            break
    raw = tok.decode(all_new)
    return {"seed": seed, "prompt": prompt, "raw": raw, "token_ids": all_new, "windows": windows,
            "stopped_at": "eos" if all_new[-1] == tok.eos_token_id else "END" if END.search(raw) else "budget"}


def semantic(model, tok, task):
    options = "\n".join(f"{letter}. {choice}" for letter, choice in zip("ABC", task["choices"]))
    prompt = task["question"] + "\n" + options + "\nAnswer:"
    tokens = [tok.encode(" " + letter) for letter in "ABC"]
    if any(len(value) != 1 for value in tokens):
        raise ValueError("semantic choices must be single tokens")
    logits = model(torch.tensor([tok.encode(prompt)])).logits[0, -1, [v[0] for v in tokens]]
    probs = logits.softmax(0).tolist()
    choice = "ABC"[probs.index(max(probs))]
    continuation = sample(model, tok, task["question"] + "\nAnswer:", 1440, [24])
    return {**task, "predicted": choice, "correct": choice == task["answer"],
            "choice_probabilities": dict(zip("ABC", probs)), "open_continuation": continuation}


def main(args):
    started = time.monotonic()
    if set(line.split(":")[0].strip() for line in Path("/proc/net/dev").read_text().splitlines()[2:]) != {"lo"}:
        raise RuntimeError("expected isolated network namespace with only loopback")
    torch.set_num_threads(args.threads)
    tok = AutoTokenizer.from_pretrained("/model", local_files_only=True, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained("/model", local_files_only=True, use_safetensors=True, trust_remote_code=False)
    if Path("/adapter").is_dir():
        model = PeftModel.from_pretrained(model, "/adapter", local_files_only=True)
    model.eval()
    with torch.inference_mode():
        if args.feedback:
            feedback = json.loads(Path("/feedback.json").read_text())
            rows = []
            for row in feedback:
                prompt = PROMPTS["B"] + row["previous"] + "\nObserved diagnostic: " + row["diagnostic"]
                prompt += "\nReplace the previous attempt with complete GNU assembly.\nAssembly:\n"
                rows.append({"track": "C", **sample(model, tok, prompt, row["seed"], [224])})
            output = {"attempts": rows}
        else:
            cases = [("B", [224]), ("A", [384, 384])]
            attempts = []
            for track, budgets in cases:
                for seed in args.seeds:
                    now = time.monotonic()
                    result = sample(model, tok, PROMPTS[track], seed, budgets)
                    result["seconds"] = round(time.monotonic() - now, 3)
                    attempts.append({"track": track, **result})
                    print(f"{track} seed={seed} tokens={len(result['token_ids'])} seconds={result['seconds']}", flush=True)
            output = {"attempts": attempts, "semantic": [semantic(model, tok, task) for task in
                                                           json.loads(Path("/semantic.json").read_text())]}
    output.update(wall_seconds=round(time.monotonic() - started, 3), max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  threads=args.threads, sampling={"temperature": 0.8, "top_k": 50, "top_p": 0.95},
                  network_interfaces=["lo"], context_window=model.config.n_positions)
    Path("/out/generation.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threads", type=int, default=3)
    parser.add_argument("--seeds", type=int, nargs="+", default=[17, 29])
    parser.add_argument("--feedback", action="store_true")
    main(parser.parse_args())
