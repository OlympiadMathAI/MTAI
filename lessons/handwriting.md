# Read a handwritten solution

[Back to the lessons](README.md) · [Graph theory handouts](handouts/graphs/README.md)

Open a photo beside an editable copy of your work. The reader runs on your
computer. It can misread a letter or drop a hypothesis. Compare the two
versions before copying the text.

## From a notebook to text

1. Choose **Camera** or **Choose image**. You can also drag a JPEG or PNG onto
   the page or paste one from the clipboard. Use a still image up to 10 MiB
   and 24 megapixels. The camera opens only on request.
2. Rotate the image if needed. Drag a rectangle around a few lines. A narrow
   crop helps when a page has several columns, corrections or diagrams.
3. Select **Written steps** for a short passage or **One formula** for LaTeX.
   Choose **Read image**. Wait for the first scan to load the model.
4. Compare the result with your notebook. **Edit text** opens the source,
   **Preview** typesets delimited math, and **Copy** copies the source text.
   Check minus signs, fraction bars, subscripts and similar letters carefully.
5. Drag around the next step or change the image. **Append scan** preserves
   the text you have already corrected. **Undo scan** is available until
   you edit the result. If the reader reaches its limit, undo that scan
   and select a smaller area.

For a quick demonstration, choose **Try the example above** and then
**Read image**. The sketch passes through the same local model as a photo.

The app keeps the editor in the current tab. Copy your work before closing
or reloading. The server accepts requests on the loopback interface and
does not save photos or transcripts. Only the selected area goes from the
browser to the local model. Your clipboard and any files you choose to
save remain under your control. Do not expose the local server to a network.

## Run on a computer

Use the project's existing inference environment. On the MTAI Windows
workspace, start each PowerShell session with
`. 'D:\MTAI\Set-MtaiEnvironment.ps1'`. Use the environment's Python for
the commands below. The tested CPU stack uses Python 3.12, PyTorch 2.9.0,
Transformers 5.24.0, safetensors 0.8.0 and Pillow 12.2.0. The reader needs
several GB of free memory. Inference on the test laptop took tens of seconds
for single formulas. Longer passages can take minutes.

```powershell
.\.venv-inference\Scripts\python.exe -m mtai.handwriting --setup
.\.venv-inference\Scripts\python.exe -m mtai.handwriting_web --open
```

The first command is a one-time setup. It retrieves about 1.9 GB from
[the pinned PaddleOCR-VL-1.5 snapshot](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.5/tree/c58f4eb0888f3eef2be7a5e9b093476b27f4af51)
and the [KaTeX renderer](https://cdn.jsdelivr.net/npm/katex@0.19.6/dist/katex.min.js).
SHA-256 checks cover the files in the project cache. Inference uses the
built-in Transformers implementation and runs offline. If the renderer is
unavailable, edit the transcription as plain text.

The second command opens [the local reader](http://127.0.0.1:8765/).
After ten idle minutes the server releases the model. A later scan loads it
again. Press Ctrl+C in the terminal to stop the server. Use `--port 0`
to select another free port. The browser and server must use the same address.

For a single crop without a browser, run the following command. It prints
JSON with `text` and a `truncated` flag. A true flag means the 512-token
limit was reached.

```powershell
.\.venv-inference\Scripts\python.exe -X utf8 -m mtai.handwriting --image step.jpg --mode formula
```

## What has been tried

The first local checks used two human pen traces from the
[Google MathWriting excerpt](https://github.com/google-research/google-research/tree/master/mathwriting)
and one scanned English line from [IAM](https://huggingface.co/datasets/Teklia/IAM-line).
The reader reproduced the square-root expression and the English line.
It read a handwritten omega as a Latin w in the other formula.
The built-in sketch and a selected part of it also rendered in the browser.

These checks exercise the software. They give no reliable accuracy estimate
for photographed proofs. A useful next check is to compare a student's
own typed reference against a photo of the same argument, recording skipped
lines and symbol changes separately. The reader does not grade a proof,
interpret geometry diagrams or send work to Qwen, Gemini or Lean.
