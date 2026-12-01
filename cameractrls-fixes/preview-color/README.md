# cameractrls preview-color

Fixes washed-out preview colors in cameractrls 0.6.10.

## The problem

`cameraview.py` builds an SDL texture from YUV frames. It never tells SDL which YUV conversion matrix to use, so SDL falls back to BT.601. Many cameras report BT.709 or JPEG colorspace. The preview then has the wrong matrix and looks washed out. The captured file is correct, because only the preview path is affected.

Upstream `cameraview.py` in 0.6.10 has no colorspace handling and no call to `SDL_SetYUVConversionMode`.

## The patch

`preview-color.patch` does three things.

1. Import `V4L2_COLORSPACE_REC709` and `V4L2_COLORSPACE_JPEG`, and declare `SDL_SetYUVConversionMode`.
2. Store `fmt.fmt.pix.colorspace` on the camera object in `update_format`.
3. Call `SDL_SetYUVConversionMode(yuv_conversion_mode(self.cam.colorspace))` before `SDL_CreateTexture`.

`yuv_conversion_mode()` maps `V4L2_COLORSPACE_REC709` to BT.709, `V4L2_COLORSPACE_JPEG` to JPEG, and everything else to BT.601.

## Apply the patch

The patch targets `CameraCtrls/cameraview.py` inside the installed package:

```sh
cd /usr/lib/python3.*/site-packages/CameraCtrls
sudo patch -p1 --dry-run < preview-color.patch
sudo patch -p1 < preview-color.patch
```

Restart cameractrls and compare the preview.

## The PKGBUILD

`PKGBUILD` is a local repack of the distribution package. It is kept here as a record of how the patched package was built. It does not build from this directory alone.

It expects three files in the source directory:

- `cameractrls-0.6.10-2-any.pkg.tar.zst`, the Arch package for cameractrls 0.6.10-2.
- `cameraview.py`, the patched file.
- `cameraptzmidi.py`, a second file kept for its preserved ABI fix.

`noextract` keeps the package tarball unpacked, and `package()` unpacks only `usr` from it and then overwrites the two Python files. The three `sha256sums` entries match those local files, so you must regenerate them with `updpkgsums` for your own copies.

For a clean rebuild, apply `preview-color.patch` to the upstream 0.6.10 source instead of using this repack.

## License

GPL-3.0-only. The patch modifies GPL-3.0-only code.
