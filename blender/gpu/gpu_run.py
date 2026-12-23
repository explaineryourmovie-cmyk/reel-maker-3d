"""Runs a reel's scene.py with Cycles on the graphics card instead of the processor. Same scene, same samples, same denoiser.
python3 gpu_run.py <kit folder> <scene.py> --frames A B --rs 2 --spp 12 --out DIR
Stops with an error when no card is found, so a paid GPU never silently renders on its processor (ALLOW_CPU=1 = try the script without a card)."""
import os, runpy, sys


def use_gpu(bpy):
    p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):  # OptiX uses the card's ray tracing cores, CUDA works on every NVIDIA card
        try:
            p.compute_device_type = kind
            p.get_devices()
        except Exception as e:
            print('no', kind, e, flush=True)
            continue
        cards = [d for d in p.devices if d.type == kind]
        if cards:
            for d in p.devices:
                d.use = d.type == kind
            bpy.context.scene.cycles.device = 'GPU'
            bpy.context.scene.cycles.denoising_use_gpu = True
            return '%s %s' % (kind, cards[0].name)
    if os.environ.get('ALLOW_CPU'):
        return 'CPU'
    raise SystemExit('NO GPU FOUND, nothing rendered')


def main():
    kit, scene = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    sys.path[:0] = [kit, os.path.dirname(scene)]
    os.environ['KIT'] = kit
    import bpy
    import stick_stage
    setup = stick_stage.setup

    def gpu_setup(*a, **k):  # every set calls setup(), which puts Cycles back on the processor
        cam = setup(*a, **k)
        print('DEVICE', use_gpu(bpy), flush=True)
        return cam

    stick_stage.setup = gpu_setup  # reelkit and scene.py import it after this line
    os.chdir(os.path.dirname(scene))
    sys.argv = [scene] + sys.argv[3:]
    runpy.run_path(scene, run_name='__main__')


if __name__ == '__main__':
    main()
