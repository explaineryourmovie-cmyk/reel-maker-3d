# Merge Kimodo's LLM2Vec text encoder (Llama-3-8B + mntp LoRA + supervised LoRA) into ONE plain fp16 checkpoint on disk,
# shard by shard (fits Colab's ~12.7 GB RAM). The merged model then loads in 8-bit on a T4 WITHOUT peft
# (bitsandbytes 8-bit + peft LoRA load fails: "...q_proj.base_layer.CB is neither a parameter, buffer, nor extra state").
# Math = what LLM2Vec does: W' = W + (alpha/r) * B@A for each adapter (mntp merged, supervised kept as LoRA = same output).
import json, os, shutil
import torch
from huggingface_hub import snapshot_download
from safetensors import safe_open
from safetensors.torch import load_file, save_file

def _resolve(p, patterns=None):
    return p if os.path.isdir(p) else snapshot_download(repo_id=p, allow_patterns=patterns)

def _adapter(d):
    cfg = json.load(open(os.path.join(d, 'adapter_config.json')))
    assert not cfg.get('use_dora') and not cfg.get('use_rslora') and not cfg.get('fan_in_fan_out'), 'unsupported LoRA type'
    f = os.path.join(d, 'adapter_model.safetensors')
    sd = load_file(f) if os.path.exists(f) else torch.load(os.path.join(d, 'adapter_model.bin'), map_location='cpu')
    r = cfg['r']; alpha = cfg['lora_alpha']; rp = cfg.get('rank_pattern') or {}; ap = cfg.get('alpha_pattern') or {}
    mods = {}
    for k, v in sd.items():
        if '.lora_A.' in k or '.lora_B.' in k:
            ab = 'A' if '.lora_A.' in k else 'B'
            path = k.split('.lora_' + ab + '.')[0]
            mods.setdefault(path, {})[ab] = v.float()
    out = {}
    for path, m in mods.items():
        short = path.split('.layers.', 1)[-1]  # "0.self_attn.q_proj"
        rr = next((v for p, v in rp.items() if path.endswith(p)), r); aa = next((v for p, v in ap.items() if path.endswith(p)), alpha)
        out['layers.' + short] = (m['B'], m['A'], aa / rr)  # delta computed per tensor at merge time (full deltas = ~28 GB)
    return cfg, out

def merged_dir(base_id, peft_id, out='/content/llm2vec_merged'):
    if os.path.exists(os.path.join(out, 'DONE')):
        return out
    mntp = _resolve(base_id); sup = _resolve(peft_id)
    c1, d1 = _adapter(mntp); c2, d2 = _adapter(sup)
    llama = _resolve(c1['base_model_name_or_path'], ['*.safetensors', '*.json'])
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out, exist_ok=True)
    idx_f = os.path.join(llama, 'model.safetensors.index.json')
    shards = sorted(set(json.load(open(idx_f))['weight_map'].values())) if os.path.exists(idx_f) else ['model.safetensors']
    used = set(); wmap = {}; part = []; size = 0; n = 0
    def flush():
        nonlocal part, size, n
        if not part: return
        n += 1; name = f'merged-{n:05d}.safetensors'
        save_file(dict(part), os.path.join(out, name), metadata={'format': 'pt'})
        for k, _ in part: wmap[k] = name
        print('merged', name, f'({size / 1e9:.1f} GB)', flush=True); part = []; size = 0
    for sh in shards:  # stream tensor by tensor (mmap) and write ~1.5 GB files: peak RAM ~2-3 GB
        with safe_open(os.path.join(llama, sh), framework='pt') as f:
            for k in f.keys():
                v = f.get_tensor(k)
                key = k[:-len('.weight')] if k.endswith('.weight') else k
                key = key.split('.layers.', 1); key = 'layers.' + key[1] if len(key) == 2 else None
                if key is not None and (key in d1 or key in d2):
                    w = v.float()
                    for d in (d1, d2):
                        if key in d: B, A, sc = d[key]; w += (B @ A) * sc; used.add(key)
                    v = w
                v = v.to(torch.float16).contiguous(); part.append((k, v)); size += v.numel() * 2
                if size > 1.5e9: flush()
    flush()
    missing = (set(d1) | set(d2)) - used
    assert not missing, f'LoRA targets not found in base: {sorted(missing)[:5]}'
    json.dump({'metadata': {}, 'weight_map': wmap}, open(os.path.join(out, 'model.safetensors.index.json'), 'w'))
    for f in os.listdir(mntp):  # config + tokenizer from the mntp repo (what LLM2Vec loads)
        if f.endswith(('.json', '.model', '.txt')) and not f.startswith('adapter') and f != 'model.safetensors.index.json':
            shutil.copy(os.path.join(mntp, f), out)
    if os.path.exists(os.path.join(sup, 'llm2vec_config.json')):
        shutil.copy(os.path.join(sup, 'llm2vec_config.json'), out)
    for f in os.listdir(llama):  # fallback: anything the mntp repo lacks (config, tokenizer) comes from the Llama base
        if f.endswith('.json') and f != 'model.safetensors.index.json' and not os.path.exists(os.path.join(out, f)):
            shutil.copy(os.path.join(llama, f), out)
    cfg = json.load(open(os.path.join(out, 'config.json')))
    cfg.pop('auto_map', None)
    cfg['_name_or_path'] = c1['base_model_name_or_path']; cfg.pop('quantization_config', None); cfg['torch_dtype'] = 'float16'
    json.dump(cfg, open(os.path.join(out, 'config.json'), 'w'), indent=1)
    open(os.path.join(out, 'DONE'), 'w').write('ok')
    return out

if __name__ == '__main__':  # own step before kimodo (nothing else in RAM): python kimodo_merge.py
    print('== merged text encoder at', merged_dir('McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp',
                                                  'McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp-supervised'), flush=True)
