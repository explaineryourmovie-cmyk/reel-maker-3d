"""Patch the SnapUGC ECR inference code so it runs on CPU (or GPU if present) without the 4 GB Stable Diffusion download.
usage: python patch.py <ECR_inference dir>. Idempotent."""
import re, sys, os
d = sys.argv[1]
p = os.path.join(d, 'test_SnapUGC_baseline.py'); s = open(p).read()
if 'HOOKSCORE_PATCHED' not in s:
    s = s.replace('import torch\n', 'import torch\nDEV = "cuda" if torch.cuda.is_available() else "cpu"  # HOOKSCORE_PATCHED\n', 1)
    old = s[s.index('from diffusers import StableDiffusionPipeline'):s.index('model = EVQA(')]
    # SD v1.4's tokenizer + text encoder are exactly OpenAI CLIP ViT-L/14's (frozen in SD 1.x): load only those (~500 MB, not 4 GB)
    s = s.replace(old, 'from transformers import CLIPTokenizer, CLIPTextModel\nclass _P: pass\npipe = _P()\npipe.tokenizer = CLIPTokenizer.from_pretrained("openai/clip-vit-large-patch14")\npipe.text_encoder = CLIPTextModel.from_pretrained("openai/clip-vit-large-patch14")\n')
    s = s.replace('.cuda()', '.to(DEV)').replace('torch.device("cuda")', 'torch.device(DEV)')
    s = re.sub(r'torch\.load\(("[^"]+")\)', r'torch.load(\1, map_location="cpu")', s)
    s = s.replace('"submission_baseline.csv", "w"', 'os.environ.get("HOOK_OUT", "submission_baseline.csv"), "w"')
    open(p, 'w').write(s)
p = os.path.join(d, 'modules', 'EVQA.py'); s = open(p).read()
s = s.replace('.input_ids.cuda()', '.input_ids.to(next(self.text_encoder.parameters()).device)'); open(p, 'w').write(s)
for root, _, fs in os.walk(os.path.join(d, 'mPLUG_2', 'models')):
    for f in fs:
        if f.endswith('.py'):
            q = os.path.join(root, f); s = open(q).read(); t = re.sub(r"torch\.load\(([^,()]+)\)", r"torch.load(\1, map_location='cpu')", s)
            if t != s: open(q, 'w').write(t)
p = os.path.join(d, 'modules', 'efficientnet_v2.py'); s = open(p).read()
if 'effv2s_21k_ft1k_from_timm' not in s:   # dead OneDrive link -> local converted copy (effv2_convert.py)
    s = s.replace("        state_dict = model_zoo.load_url(", "        if self.cfg['model_name'].startswith('efficientnet_v2_s_21k') and os.path.exists('checkpoints/effv2s_21k_ft1k_from_timm.pth'):\n            self.load_state_dict(torch.load('checkpoints/effv2s_21k_ft1k_from_timm.pth', map_location='cpu')); return\n        state_dict = model_zoo.load_url(", 1)
    if 'import os' not in s: s = 'import os\n' + s
    open(p, 'w').write(s)
print('patched', d)
