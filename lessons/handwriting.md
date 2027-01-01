# Read a handwritten solution

[Back to the lessons](README.md) · [Graph theory handouts](handouts/graphs/README.md)

Open a photo or PDF beside an editable copy of your work. The reader runs
on your computer. It can misread a letter or drop a hypothesis. Compare the two
versions before copying the text.

## Build a solution on blank paper

Use the **Solution** area like an unruled page. Click a blank spot to write
there, or use **+ Text** for a new block. The paper grows down as you work.
For example, keep a counting grid on the left, type the case beside it and
put a displayed equation below them.

1. Drag a box on the original around a diagram, grid or handwritten note.
   Choose **Place figure** to keep the crop as an image, without OCR.
   With no crop, it places the whole visible source page. Include the labels,
   arrowheads and any notes needed to read the drawing.
2. Drag the figure or a block’s upper left handle to move it. Drag the
   lower right corner horizontally to change its width. Figures retain
   their proportions. On a focused handle, use the arrow keys for small
   changes and hold Shift for larger steps.
3. Click a text block to edit it. Choose **Preview** to typeset equations
   and hide handles. Use **Edit** to return. **Undo** reverses the latest
   placement, adjustment or removal. Use normal text undo while typing.
4. **Copy** copies text in top-to-bottom, then left-to-right order.
   **Save** downloads a read-only `mtai-paper.html` with the text, math and
   embedded figures in place. Open it in a modern browser. To keep editing,
   leave the original tab open. Check the crops for private details before
   sharing. Clearing the paper removes all blocks.

Figures preserve the marks you selected. The reader cannot infer a right
angle, count grid entries or check an argument from their appearance.

## Review a long solution

Suppose your first page is a drawing and the next page is an angle chase.

1. Open the file, select the first page of the solution and turn it upright.
   Choose **Written steps** and **Read in sections** (**Qismlab oʻqish**).
   Without a crop, **Include page** brings in the next PDF page in the same
   orientation. Include up to five consecutive pages at a time.
2. Check the cuts before reading. Choose **Keep page as image** for a
   diagram, **Split into sections** for prose, and **Skip** for an unwanted
   heading. You can also select **Keep image** for an individual region.
   The suggestions use horizontal gaps in the ink. They can mistake dense
   text for a figure or divide a formula. For columns or a diagram alongside
   prose, close the review and select a smaller rectangle first.
3. Choose **Start reading**. The computer reads one section at a time.
   **Stop after this section** lets the current request finish. Start again
   to read only the waiting sections, or add the rest as images.
4. Check each draft, including the very last line. Correct the text beside
   the original or choose **Retry** for one section. **Enlarge** shows
   more detail. **Preview** typesets marked equations. Unexpected letters
   outside Latin, Greek or Cyrillic may trigger a warning. A draft can omit a
   whole step without showing a warning. Compare labels, subscripts, signs
   and the words connecting the equations.
   On pages with colored writing, **Compare colored ink** makes a second
   draft from a high-contrast copy that suppresses gray ruling. This can
   also hide pencil, black ink and printed text. Use **Swap readings** to
   move the better draft into the editor. You can swap back. Only the
   editable text and its original image go onto the paper.
5. Choose **Add to solution**. By default each original appears just before
   its text. Even if you turn off **Include original ink with text**, the
   reader keeps images for unread, failed, short or interrupted sections
   as well as suspected cuts, unexpected letters or unfinished equations.
   **Skip** excludes that part entirely.
   **Undo** removes the batch in one step. Save the paper before closing
   or reloading the tab.

Each section has its own 224-token limit. Long repetitions also stop the
reader and flag the draft. Splitting a page creates more room for later
steps. It cannot guarantee a correct transcription or a valid argument.

## From a notebook to text

1. Choose **Camera** or **Choose file**. You can also drag a JPEG or PNG onto
   the page or paste one from the clipboard. Use a still image up to 10 MiB
   and 24 megapixels. The camera opens only on request.
2. Rotate the image if needed. Drag a rectangle around a few lines. A narrow
   crop helps when a page has several columns, corrections or diagrams.
3. Select **Written steps** for a short passage or **One formula** for LaTeX.
   Choose **Read image**. Wait for the first scan to load the model.
4. Compare the result with your notebook. **Edit** opens the source,
   **Preview** typesets delimited math, and **Copy** copies the source text.
   Check minus signs, fraction bars, subscripts and similar letters carefully.
5. Drag around the next step or change the image. **Add scan** preserves
   the text you have already corrected. **Undo** is available until
   you edit the result. If the reader reaches its limit, undo that scan
   and select a smaller area.

For a quick demonstration, choose **Try the example above** and then
**Read image**. The sketch passes through the same local model as a photo.

## Read a PDF

Choose a PDF in **Choose file** or drop it onto the page. Use an unlocked
file up to 32 MiB and 1,000 pages. The reader displays one page at a time.
Jump to a page by number or use the arrows. The magnifying glass enlarges a
page for cropping. **Rotate** turns the entire document a quarter-turn.
Click twice for an upside-down scan. Changing pages resets the crop and
zoom but keeps the rotation and everything on your paper. Opening another
file resets rotation.

- For a scan, use **Read in sections** or drag around a few lines and
  choose **Read image**. A single pass has a 512-token limit.
- For selectable text, **Use page text** appends the entire current page
  without running OCR. It appears only if there is a usable text layer and
  no crop is selected. **Full page** clears the crop. The text layer can
  omit handwritten annotations or scramble formulas and column order.
  Check the original before copying. **Undo** reverses the latest import.
- If an unusual font, image or annotation is missing in the preview, try a
  screenshot of the relevant lines. PDF import is a browser feature. The
  command-line image reader still takes JPEG and PNG only.

## Read Uzbek notes

Use the language menu to switch between **English** and **Oʻzbekcha**.
The same multilingual model reads your original writing in either interface.
Switching languages keeps your layout intact. In Uzbek, choose
**Fayl tanlash** to open a file, **Matn** for prose and **Oʻqish** to read it.
For a formula, choose **Bitta formula**. **Chizma qoʻshish** places a figure.
**Saqlash** saves the layout. Letter tools edit the selected text block.

- **Oʻ va Gʻ ni tuzatish** standardizes common apostrophe variants in words.
  For example, `to'g'ri` becomes `toʻgʻri`. Use the letter buttons to insert
  a missing letter or replace selected text.
- Cyrillic recognition is experimental. Check **ў**, **ғ**, **қ** and **ҳ**
  against the page. The reader flags unfamiliar Cyrillic letters and leaves
  those words intact during conversion. It cannot catch every substitution.
- **Lotinga oʻtkazish** converts Uzbek Cyrillic prose to Latin script. For
  example, `Тўғри тўртбурчак` becomes `Toʻgʻri toʻrtburchak`. Check names,
  special spellings and unmarked equations. Both editing tools skip math
  enclosed in `$…$`, `$$…$$`, `\(…\)` or `\[…\]`. Use **Qaytarish** to
  reverse the latest change before further edits.

The app keeps the editor in the current tab. Save your work before closing
or reloading. The server accepts requests on the loopback interface and
does not save photos or transcripts. PDF.js opens the file inside the browser.
Only the page or crop you ask to scan goes to the local model as an image.
Your clipboard and any files you choose to save remain under your control.
Do not expose the local server to a network.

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
[the pinned PaddleOCR-VL-1.5 snapshot](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.5/tree/c58f4eb0888f3eef2be7a5e9b093476b27f4af51),
[PDF.js 5.4.624](https://github.com/mozilla/pdf.js/releases/tag/v5.4.624)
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

Browser checks covered moving, resizing and restoring a cropped grid,
carrying a drawing over to another PDF page, and using Uzbek text and math
alongside an illustration. The export test checks the inert HTML and
embedded image data with synthetic inputs.

The first local checks used two human pen traces from the
[Google MathWriting excerpt](https://github.com/google-research/google-research/tree/master/mathwriting)
and one scanned English line from [IAM](https://huggingface.co/datasets/Teklia/IAM-line).
The reader reproduced the square-root expression and the English line.
It read a handwritten omega as a Latin w in the other formula.
The built-in sketch and a selected part of it also rendered in the browser.

A two-page image-only PDF and an eight-page typeset handout exercised
page selection, cropping and text import. On two lines of printed Uzbek
Latin, the PDF scan matched the reference after apostrophe cleanup.
In a separate printed Cyrillic image, OCR read `Тўғри` as `Тӱҥри` and
`бўйи` as `буйи`. The warning caught the unfamiliar letters in the first
word. The second error still required a human reader.
[PaddleOCR lists Uzbek Latin](https://www.paddleocr.ai/v3.4.1/en/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.html#6-faq)
among its supported languages. These examples used a typeset italic font.

One two-page handwriting check kept the drawing intact and divided the
next page into six regions including the header. The ordinary reading
returned text in all six regions in about 275 seconds of CPU wall time.
It missed a side equation and changed several letters and subscripts,
including the conclusion. A second pass on colored ink recovered some
point names but introduced another symbol error. This check used a local
PDF rasterizer. Rendering the same page with the browser's PDF.js produced
different character substitutions. Compare both drafts against the ink.

On one identical region, enabling the generation cache for that request
reduced elapsed time from 612 to 68 seconds with the same 324 characters
of output. The slower pass was stopped after recording that region. This
single comparison includes model startup and does not predict timings on
other computers. No complete single-pass transcription was scored.

These checks exercise the software. They give no reliable accuracy estimate
for photographed proofs. A useful next check is to compare a student's
own typed reference against a photo of the same argument, recording skipped
lines and symbol changes separately. The reader does not grade a proof,
interpret geometry diagrams or send work to Qwen, Gemini or Lean.
