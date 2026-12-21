"""The EfficientNetV2-S weights the ECR model expects (da2so port, efficientnet_v2_s_21k_ft1k) were on a dead OneDrive link.
They are Google's ImageNet-21k->1k EfficientNetV2-S checkpoint, the same one timm ships as tf_efficientnetv2_s.in21k_ft_in1k.
Both ports keep the TF layer order inside the blocks; only stem/head sit elsewhere. Reorder, check every shape, save.
usage: python effv2_convert.py <ECR_inference dir>  -> checkpoints/effv2s_21k_ft1k_from_timm.pth"""
import sys, os, torch, timm
E = sys.argv[1]; sys.path.insert(0, E)
from modules.efficientnet_v2 import EfficientNetV2
d = EfficientNetV2('s', in_channels=3, n_classes=50, pretrained=False)
t = timm.create_model('tf_efficientnetv2_s.in21k_ft_in1k', pretrained=True)
keep = lambda k: 'num_batches_tracked' not in k
dk = [k for k in d.state_dict() if keep(k)]
order = lambda ks, stem, head: [k for k in ks if k.startswith(stem)] + [k for k in ks if k.startswith('blocks.')] + [k for k in ks if k.startswith(head)]
dk = order(dk, ('stem_',), ('head_',)); ts = t.state_dict(); tk = order([k for k in ts if keep(k)], ('conv_stem', 'bn1'), ('conv_head', 'bn2'))
assert len(dk) == len(tk), (len(dk), len(tk))
sd = d.state_dict()
for a, b in zip(dk, tk):
    assert sd[a].shape == ts[b].shape, (a, b, sd[a].shape, ts[b].shape); sd[a] = ts[b].clone()
out = os.path.join(E, 'checkpoints', 'effv2s_21k_ft1k_from_timm.pth'); torch.save(sd, out); print('converted', len(dk), 'tensors ->', out)
