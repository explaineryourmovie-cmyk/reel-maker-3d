# Hook score (free, zero Claude)
Predicts the share of viewers who keep watching past 5 s (ECR) with Snap's SnapUGC engagement model (ECCV 2024, VQualA baseline, SROCC ~0.66).
Phone: GitHub -> Actions -> "Hook score" -> Run workflow -> videos = repo paths, comma separated (e.g. our render, the ref).
Result: run summary page + blender/hook_scores/<date>.md. Use it to RANK versions (hook A vs B, ours vs ref), not as exact views.
First run downloads ~8 GB of weights from the authors' Google Drive and caches them; if Drive says "too many downloads", re-run later.
Licence: the model repo has no licence file -> fine for scoring our own drafts, not for selling inside an app.
