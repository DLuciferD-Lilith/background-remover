<p align="center"><img src="icon.png" width="110" alt=""></p>
<h1 align="center">Background Remover</h1>
<p align="center">Remove image backgrounds on Windows with one click.<br>It runs entirely on your computer: no uploads, no account, no internet needed.</p>

![Background removed with AI](docs/auto-remove.png)

## What it does

Open a photo, press **Remove Background**, and save a transparent PNG. A local AI model finds the subject. When you want more control, you can remove a color with a click, erase or restore by brush, or work inside a rectangle.

## Download

Get `Background-Remover-Setup-2.1.exe` from the [Releases](../../releases) page and run it.

- Windows 10 or 11, 64-bit, with the Microsoft Edge WebView2 Runtime (included in Windows 11)
- About 350 MB of disk space. The AI step can use around 5 GB of memory while it runs
- No administrator rights and no graphics card needed

GitHub Actions builds the installer from the source code in this repository. It is not code-signed, so Windows SmartScreen may show an "unknown publisher" warning.

## One-click color removal

Some images don't need AI. Logos, product shots, drawings and screenshots often have a plain background, and the **Remove Color** tool (`C`) clears it with one click.

![Color removal: before, one click, remove everywhere](docs/color-removal.gif)

**1. Click the color.** The app reads the exact color under the pointer and removes the area connected to that spot. Here the teal background is gone, but the area enclosed by the handle is still there because it isn't connected to the rest.

![After one click](docs/color-2-click.png)

**2. Turn on "Remove everywhere".** The same color is removed across the whole image, including enclosed gaps. The result updates immediately, with no need to click again.

![Remove everywhere](docs/color-3-everywhere.png)

| Option | What it does |
|---|---|
| **Tolerance** | How similar a color must be to be removed. Move the slider after clicking and the result updates live |
| **Remove everywhere** | Off: only the area connected to your click. On: every matching pixel in the image |
| **Protect the subject** | Uses the AI mask so that similar colors inside the subject, such as dark hair on a black background, are left alone. It works once the AI status shows *Ready* |
| **Draw a rectangle** | Drag instead of clicking to remove the picked color only inside that rectangle |

Edges are softened within two pixels of the removed area, and the background tint is reduced there, so cutouts don't keep a colored outline.

## All tools

| Tool | Key | Use |
|---|---|---|
| Remove Background | `A` | AI removes the whole background |
| Smart Rectangle | `S` | AI removes the background only inside a rectangle |
| Remove Color | `C` | Click a color to remove it |
| Erase Rectangle | `R` | Erase everything inside a rectangle |
| Erase Outside | `K` | Erase everything outside a rectangle |
| Eraser | `B` | Erase with a round or square brush |
| Restore | `G` | Brush the original image back |
| Crop | `X` | Crop, or save the selection as a separate file |
| Pan | `H` | Move around; also right-drag or hold `Space` |

More shortcuts: `Ctrl+O` open, `Ctrl+V` paste, `Ctrl+C` copy with transparency, `Ctrl+S` save, `Ctrl+Shift+S` save as, `Ctrl+Z` / `Ctrl+Y` undo and redo, `F` fit to screen, `[` `]` brush size, wheel to zoom.

**Opens:** PNG, JPG, WEBP, BMP, GIF, TIFF. **Saves:** PNG, WEBP.

You can also right-click an image in File Explorer and choose **Remove background**, if you leave that option on during setup.

![Setup](docs/setup.png)

## Your files

- Images are processed locally. The app opens no network port, and its pages are blocked from making network requests.
- Saving a PNG or WEBP replaces the file you opened. The first time it does so in a session, it keeps a copy of the old file in `%LOCALAPPDATA%\ArkaPlanSilici\yedek`. These backups stay there until you delete them.
- Saving a JPG creates a PNG next to it. The JPG and any existing PNG are left untouched.

## Language

English and Turkish. The app follows your Windows language, and you can switch with **TR / EN** at the bottom of the window. The program folder and exe are named *Arka Plan Silici*, which is Turkish for "Background Remover".

## Build from source

Python 3.14 on Windows:

```
pip install -r requirements.txt
python download_model.py
python app.py photo.jpg
```

Use `python build.py` to create the installer in `build/release`. Code comments are in Turkish.

## Credits

The AI model is [BiRefNet](https://github.com/ZhengPeng7/BiRefNet) (lite), from the [ONNX export](https://huggingface.co/onnx-community/BiRefNet_lite-ONNX) by onnx-community. The app is built with [pywebview](https://pywebview.flowrl.com/), [ONNX Runtime](https://onnxruntime.ai/), [Pillow](https://python-pillow.org/), [NumPy](https://numpy.org/) and [PyInstaller](https://pyinstaller.org/).

## License

**Free to use. Not for sale.** You can use, share and modify this app for free, as long as you keep the copyright and license notice. You may not sell it, or sell a product or service that is mainly this app. See [LICENSE](LICENSE) (MIT with the Commons Clause).

The AI model and the libraries listed above have their own licenses.

Made by **DluciferD**
