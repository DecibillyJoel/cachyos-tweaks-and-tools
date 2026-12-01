# joescope

Runs a game under gamescope with a performance-oriented environment. It detects the GPU and the output resolution, then builds the gamescope command line.

## Use

```sh
joescope ./game
joescope -- -dx11 ./game
```

Everything after `--` goes to gamescope as the command to run. Without `--`, the first unrecognised argument starts the command.

## Options

| Option | Effect |
| --- | --- |
| `-n`, `--no-hud` | Hide the MangoHud overlay. |
| `-l`, `--low-res` | Run the game at 1920x1080 or 1280x720, then scale to the output. |
| `-w`, `--windowed` | Do not start gamescope fullscreen. |
| `-b`, `--borderless` | Force borderless window mode. Needs `--windowed`. |
| `-f`, `--fps-limit [N]` | Cap frames. Default 162, for VRR headroom. |
| `-c`, `--compat-32bit` | Keep 32-bit driver paths, for old titles. |
| `--wayland` | Use Wine's Wayland driver inside gamescope. |

## gamescope flags it sets

| Flag | Source |
| --- | --- |
| `-W <width> -H <height>` | Output resolution from `xdpyinfo`, fallback 2560x1440. |
| `--adaptive-sync` | Always. |
| `-r <fps>` | Only with `--fps-limit`. |
| `-f` | Unless `--windowed`. |
| `-b` | Only with `--borderless`. |
| `-w <width> -h <height>` | Only with `--low-res`, and only when the output is larger than the target. |
| `--expose-wayland` | Only with `--wayland`. |
| `--immediate-flips --` | Always, last. |

## Environment it sets

Always:

- `DXVK_FRAME_RATE=0`, `DXVK_PRESENT_MODE=mailbox`, `DXVK_CONFIG="dxgi.syncInterval=0;dxgi.maxFrameRate=0"`
- `vblank_mode=0`
- `PROTON_FORCE_FPS_LIMIT=0`
- `MANGOHUD_CONFIG`, built from `font_size=24`, `cpu_stats`, `gpu_stats`, `fps`, `frametime` and `fps_limit`

NVIDIA:

- `PROTON_NVIDIA_NVOPTIX=1`, `PROTON_LOCAL_SHADER_CACHE=1`
- `__NV_PRIME_RENDER_OFFLOAD=1`, `__VK_LAYER_NV_optimus=NVIDIA_only`, `__GLX_VENDOR_LIBRARY_NAME=nvidia`
- `VK_DRIVER_FILES=/usr/share/vulkan/icd.d/nvidia_icd.json`, unless `--compat-32bit`

AMD:

- `VK_DRIVER_FILES` for both `radeon_icd.x86_64.json` and `radeon_icd.i686.json`
- `RADV_PERFTEST=gpl`, `RADV_DEBUG=async_compute`
- `ENABLE_LAYER_MESA_ANTI_LAG=1`

## Known issues

- `PROTON_USE_NTSYNC`, `WINE_USE_NTSYNC`, `PROTON_NO_WM_DECORATION`, `WINE_NO_WM_DECORATION`, `PROTON_NVIDIA_LIBS` and `PROTON_NVIDIA_LIBS_NO_32BIT` are no longer read by current Proton. They are harmless and do nothing.
- `__GL_MaxFramesAllowed=1` limits the NVIDIA driver to one frame in flight. It costs frames in most titles. Remove it if you see low GPU use.
- `--fps-limit` without a value caps at 162. Pass a number for a different cap.
- The script reads the output size with `xdpyinfo`, so it needs an X display. Under a pure Wayland session it falls back to 2560x1440.
- The MangoHud overlay uses `MANGOHUD_CONFIG`, not the gamescope `--mangoapp` flag. The `--mangoapp` line is commented out in the script.

## Install

Add the repository first. See the top-level `README.md`.

```sh
sudo pacman -S cachyos-tweaks-and-tools
```

The package installs `joescope` to `/usr/bin/`. It needs `gamescope`, `lspci` from `pciutils`, and `xdpyinfo` from `xorg-xdpyinfo`. The script is not tied to CachyOS despite the comment in the header.

To install by hand instead:

```sh
sudo install -Dm755 joescope /usr/local/bin/joescope
```

`/usr/local/bin` must be on `PATH`.
