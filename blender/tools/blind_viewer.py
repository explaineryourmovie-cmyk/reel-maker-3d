#!/usr/bin/env python3
"""Is the story easy to understand? A viewer that knows NOTHING about it (Gemini, free tier) watches each video once and tells the story back.
usage: GEMINI_KEY=... python3 blind_viewer.py video.mp4|https://www.youtube.com/shorts/ID [more videos]   -> prints one JSON answer per video
It gives no score: compare its story, its wrong guesses and its confusing moments with the plan, and with the same answers for the ref."""
import json, os, sys, time
if sys.argv[1:2] == ['--song']: os.execv(sys.executable, [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'song_viewer.py')] + sys.argv[2:])
from gemini_review import req, upload, B
ASK = """You are scrolling Instagram and this short animated reel comes up. You know nothing about it. Watch it once, picture and captions only.
Answer in JSON with these keys:
first_2_seconds: what you think is happening in the first 2 seconds, in one sentence, and what you look at first;
story: the whole story told back in 6-10 short sentences, only what the pictures really show;
why: for each main character, what they want and why they act like that;
confusing: list of {time, what, your_guess} for every moment where you were unsure what is happening, who someone is, what an object is, or how one scene leads to the next. Be strict, empty list only if truly nothing;
ending: what the ending means;
glitches: list of {time, what} for body parts, objects or motion that look broken."""
names = [m['name'].split('/')[-1] for m in json.loads(req(B + '/v1beta/models?pageSize=200')[0])['models'] if 'generateContent' in m.get('supportedGenerationMethods', [])]
MODELS = [m for m in sorted(names, reverse=True) if m.startswith('gemini-') and 'flash' in m and not any(x in m for x in ('image', 'tts', 'live', 'audio', 'native', '2.0', '2.5', 'omni'))]
print('models', MODELS, flush=True); MODELS = MODELS[:4] * 3   # newest first, busy ones get another try
for v in sys.argv[1:]:
    if v.startswith('http'): part = {'file_data': {'file_uri': v}}
    else: f = upload(v); part = {'file_data': {'file_uri': f['uri'], 'mime_type': f['mimeType']}}
    body = json.dumps({'contents': [{'parts': [part, {'text': ASK}]}], 'generationConfig': {'responseMimeType': 'application/json', 'temperature': .2}}).encode()
    for m in MODELS:
        try: r, _ = req(f'{B}/v1beta/models/{m}:generateContent', body, {'Content-Type': 'application/json'}); break
        except SystemExit as e: print('skip', m, str(e)[-160:], flush=True); time.sleep(20)
    else: continue
    print('=====', v, m); print(json.loads(r)['candidates'][0]['content']['parts'][0]['text'], flush=True)
