"""Fake `blender` CLI on top of pip bpy (no Blender binary needed). Lets tools written for
`blender -b file.blend --python-expr E -P script.py -- args` (e.g. EL4CTEO/blender-skills) run headless
on GitHub runners / Claude cloud. Use the `blender` wrapper next to this file as BLENDER_EXE."""
import sys, runpy

def main(argv):
    rest, i = [], 0
    if '--' in argv:
        k = argv.index('--'); argv, rest = argv[:k], argv[k + 1:]
    import bpy
    if argv[:1] == ['--version'] or argv[:1] == ['-v']:
        print('Blender ' + bpy.app.version_string); return 0
    exit_code, actions = 0, []
    while i < len(argv):
        a = argv[i]
        if a in ('-b', '--background', '--factory-startup', '-noaudio', '--disable-autoexec'): pass
        elif a == '--python-exit-code': exit_code = int(argv[i + 1]); i += 1
        elif a in ('--python-expr',): actions.append(('expr', argv[i + 1])); i += 1
        elif a in ('-P', '--python'): actions.append(('file', argv[i + 1])); i += 1
        elif a.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=a)
        elif a.startswith('-'): print('bpy_blender: ignoring flag', a, file=sys.stderr)
        i += 1
    sys.argv = ['blender'] + argv + ['--'] + rest
    try:
        for kind, val in actions:
            if kind == 'expr': exec(compile(val, '<expr>', 'exec'), {'__name__': '__main__'})
            else: runpy.run_path(val, run_name='__main__')
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    except Exception:
        import traceback; traceback.print_exc(); return exit_code or 1
    return 0

if __name__ == '__main__':
    sys.stdout.reconfigure(line_buffering=True)
    sys.exit(main(sys.argv[1:]))
