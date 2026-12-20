#!/usr/bin/env python3
"""Gemini video review: watches OUR render next to the REF in motion and lists every glitch/loss with timestamps.
Usage: python3 gemini_review.py ours.mp4 ref.mp4 [notes.txt] > review.md
Key: env GEMINI_KEY or ~/.gemini_key (never stored in the project folder). Model: env GEMINI_MODEL (default gemini-2.5-pro).
Free tier: a few calls per day on pro; fall back to gemini-2.5-flash if it says quota."""
import json, os, sys, time, urllib.request, urllib.error, mimetypes

KEY = os.environ.get('GEMINI_KEY') or open(os.path.expanduser('~/.gemini_key')).read().strip()
MODEL = os.environ.get('GEMINI_MODEL', 'gemini-2.5-pro')
B = 'https://generativelanguage.googleapis.com'

def req(url, data=None, headers=None, method=None):
    h = {'x-goog-api-key': KEY}; h.update(headers or {})
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=600) as f: return f.read(), f.headers
    except urllib.error.HTTPError as e: sys.exit(f'HTTP {e.code} {url.split("?")[0]}: {e.read()[:600]}')

def upload(path):
    size = os.path.getsize(path); mt = mimetypes.guess_type(path)[0] or 'video/mp4'
    _, hd = req(B + '/upload/v1beta/files', json.dumps({'file': {'display_name': os.path.basename(path)}}).encode(),
                {'X-Goog-Upload-Protocol': 'resumable', 'X-Goog-Upload-Command': 'start', 'X-Goog-Upload-Header-Content-Length': str(size),
                 'X-Goog-Upload-Header-Content-Type': mt, 'Content-Type': 'application/json'})
    body, _ = req(hd['X-Goog-Upload-URL'], open(path, 'rb').read(), {'X-Goog-Upload-Offset': '0', 'X-Goog-Upload-Command': 'upload, finalize'})
    f = json.loads(body)['file']
    while f.get('state') == 'PROCESSING':
        time.sleep(4); f = json.loads(req(B + '/v1beta/' + f['name'])[0])
    if f.get('state') != 'ACTIVE': sys.exit('upload failed: ' + json.dumps(f))
    return f

PROMPT = """You are a strict senior animation director. VIDEO 1 = OUR remake. VIDEO 2 = the REFERENCE it must beat shot for shot.
Watch both IN MOTION. Be harsh and concrete, no praise padding.
1. GLITCHES in VIDEO 1, each with a timestamp (mm:ss.s): bodies passing through each other, popping/teleporting, sliding feet, limbs bending wrong, objects floating, flicker, things appearing/vanishing, camera jerks.
2. CLARITY: per shot of VIDEO 1, can a first-time viewer tell in 1 second what is happening and who matters? Timestamp every unclear moment.
3. SHOT-BY-SHOT vs REFERENCE: for each reference shot (timestamp), say what the reference shows (set, action, angle, framing) and whether VIDEO 1 matches or beats it on: staging/angle, clarity, lighting, acting, attention grab. Verdict per shot: WIN / LOSE / TIE, with the one fix that would turn a LOSE into a WIN.
4. HOOK (first 5 s): which hook grabs harder and why.
5. Top 5 fixes ranked by impact.
6. SCORES (strict, out of 10, REFERENCE = the bar; a 10 means clearly better than the reference). End with exactly this block:
SCORES ours/ref: hook=X/Y staging=X/Y camera=X/Y clarity=X/Y lighting=X/Y acting=X/Y glitch_free=X/Y story_match=X/Y overall=X/Y
EXTRA NOTES FROM THE CREATOR:
"""

def main():
    ours, ref = sys.argv[1], sys.argv[2]
    notes = open(sys.argv[3]).read() if len(sys.argv) > 3 else ''
    f1, f2 = upload(ours), upload(ref)
    body = {'contents': [{'parts': [{'text': 'VIDEO 1 (ours):'}, {'file_data': {'mime_type': f1['mimeType'], 'file_uri': f1['uri']}},
                                    {'text': 'VIDEO 2 (reference):'}, {'file_data': {'mime_type': f2['mimeType'], 'file_uri': f2['uri']}},
                                    {'text': PROMPT + notes}]}],
            'generationConfig': {'temperature': 0.3}}
    out, _ = req(B + f'/v1beta/models/{MODEL}:generateContent', json.dumps(body).encode(), {'Content-Type': 'application/json'})
    j = json.loads(out)
    print(''.join(p.get('text', '') for p in j['candidates'][0]['content']['parts']))
    for f in (f1, f2):
        try: req(B + '/v1beta/' + f['name'], method='DELETE')
        except Exception: pass

if __name__ == '__main__': main()
