#!/usr/bin/env python3
"""Does the SONG make people leave? Viewers who CAN HEAR (Gemini) watch each version with no hint about sound or results, then only the
versions marked + get a second, direct question about the song. Run by the blind-view workflow when request.txt starts with '--song'.
usage: song_viewer.py [+]video.mp4 ...    Make the versions by swapping the audio (own song / no sound / a hit reel's sound).
AI viewers are a hint, never proof: compare versions with each other, don't read the scores as real retention."""
import json, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from gemini_review import req, upload, B
WHO = ['a 19-year-old student in Jakarta', 'a 24-year-old guy in Texas who goes to the gym', 'a 21-year-old student in Delhi', 'a 26-year-old woman in London']
OPEN = """You are {who}, half bored, scrolling Instagram Reels with the sound on. This reel from a page you don't follow comes up. Be honest, most reels get swiped away.
Answer in JSON: leave_at: the second you would swipe away (the full length if you'd stay to the end); why: the main thing that made you want to leave or lose interest, in one sentence;
second_reason: the next one; best: what worked best; about_me: 0-10, how much it felt like my own life; stay: 0-10; like: 0-10; send: 0-10, how likely I'd send it to someone; send_to: who, or nobody."""
SONG = """You are {who}. You just watched this reel with the sound on. Answer in JSON:
heard: describe the music and sounds you actually hear and when they change (say 'silent' if there is none); song_fit: 0-10, how well the song fits the story; song_pull: 0-10, how much the song itself makes you keep watching;
biggest_problem: exactly one of "song", "opening", "story", "not relatable", "visuals", "ending", "nothing"; ranking: all of song, opening, story, not relatable, visuals, ending from most to least harmful; why: one sentence."""
names = [m['name'].split('/')[-1] for m in json.loads(req(B + '/v1beta/models?pageSize=200')[0])['models'] if 'generateContent' in m.get('supportedGenerationMethods', [])]
MODELS = [m for m in sorted(names, reverse=True) if m.startswith('gemini-') and 'flash' in m and not any(x in m for x in ('image', 'tts', 'live', 'audio', 'native', 'omni', '2.0'))]
print('models', MODELS, flush=True); lock = threading.Lock()
def ask(job):
    v, part, i, kind = job
    body = json.dumps({'contents': [{'parts': [part, {'text': (OPEN if kind == 'open' else SONG).format(who=WHO[i])}]}], 'generationConfig': {'responseMimeType': 'application/json', 'temperature': .7}}).encode()
    order = MODELS[i % 2:] + MODELS[:i % 2]   # the same viewer uses the same model on every version, unless it is busy
    err = ''
    for m in order[:5] * 2:
        try: out = json.loads(req(f'{B}/v1beta/models/{m}:generateContent', body, {'Content-Type': 'application/json'})[0])['candidates'][0]['content']['parts'][0]['text']; out = json.dumps(json.loads(out)); break
        except (SystemExit, Exception) as e: err = str(e)[-120:].replace('\n', ' '); time.sleep(6)
    else: out = 'FAILED ' + err
    with lock: print('ANSWER', kind, v, f'viewer{i}', m, out, flush=True)
paths = sys.argv[1:]
with ThreadPoolExecutor(6) as ex:
    parts = list(ex.map(lambda p: (lambda f: {'file_data': {'file_uri': f['uri'], 'mime_type': f['mimeType']}})(upload(p.lstrip('+'))), paths))
    jobs = [(p.lstrip('+').split('/')[-1], q, i, 'open') for i in range(len(WHO)) for p, q in zip(paths, parts)]
    jobs += [(p[1:].split('/')[-1], q, i, 'song') for i in range(len(WHO)) for p, q in zip(paths, parts) if p[0] == '+']
    list(ex.map(ask, jobs))
