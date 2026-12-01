# cameractrls-fixes

Two fixes for [cameractrls](https://github.com/soyersoyer/cameractrls). Both target version 0.6.10.

| Directory | Problem | Kind |
| --- | --- | --- |
| `restore-on-stream/` | A preset is not reloaded when an application starts a stream. | Daemon |
| `preview-color/` | Preview colors are washed out when the source reports BT.709. | Source patch |

## restore-on-stream

Upstream `cameractrlsd` watches devices with inotify and reacts to `IN_CREATE` only. It loads `preset=load_1` when the device appears, and never again when a stream starts. Many cameras reset their controls on stream start, so the preset is lost.

The daemon reads the USB streaming interface's `bAlternateSetting` file in sysfs. A value above zero means a stream is active. It reloads the preset once, after a 1 s settle delay, and does not touch the camera while the stream runs. It never captures video and never holds the camera open.

## preview-color

`cameraview.py` builds an SDL texture from YUV frames and never sets the YUV conversion matrix. SDL then uses BT.601. When the camera reports BT.709, the preview is washed out.

The patch reads `V4L2_COLORSPACE_*` from the format and calls `SDL_SetYUVConversionMode` before it creates the texture.

## License

`restore-on-stream` is MIT. `preview-color` patches GPL-3.0-only code and stays under GPL-3.0-only.
