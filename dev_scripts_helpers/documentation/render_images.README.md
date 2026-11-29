<!-- toc -->

- [`render_images.py` tool](#render_imagespy-tool)
  * [How to use](#how-to-use)
    + [Processing Multiple Files](#processing-multiple-files)
    + [Batch Rendering](#batch-rendering)
    + [Vector PDF Figures](#vector-pdf-figures)

<!-- tocstop -->

# `render_images.py` tool

- The `render_images.py` tool replaces image code in Markdown/LaTeX files (e.g.,
  `plantUML` or `mermaid` code for diagrams) with rendered images.
- Location: `dev_scripts_helpers/documentation/render_images.py`
- Typical usage to render images in a Markdown file:
  ```bash
  > render_images.py -i knowledge_graph/vendors/README.md --action render --run_dockerized
  ```

## How to use

1. If you don't include the option `--run_dockerized`, make sure `plantuml` and
   `mermaid` are installed on your machine. The easiest way is to use the Docker
   container. All the packages typically needed for development are installed in
   the container.

2. How to use:
   ```bash
   > render_images.py -h
   ```

- We try to let the rendering engine do its job of deciding where to put stuff
  even if sometimes it's not perfect. Otherwise, with any update of the text we
  need to iterate on making it look nice: we don't want to do that.

- `.md` files should be linted by our tools.

3. If you want to use `open` action, make sure that your machine is able to open
   `.html` files in the browser.

### Processing Multiple Files

The tool supports three ways to process multiple files:

1. **Comma-separated list**: Use `--files="file1.md,file2.md,file3.md"` to specify
   multiple files separated by commas.

   ```bash
   > render_images.py --files="file1.md,file2.md,file3.md" --action render
   ```

2. **File containing list**: Use `--from_files="list.txt"` where `list.txt`
   contains one file path per line. Empty lines and lines starting with `#` are
   ignored.

   Example `list.txt`:
   ```
   # Files to render
   docs/chapter1.md
   docs/chapter2.md

   # More files
   docs/chapter3.md
   ```

   ```bash
   > render_images.py --from_files="list.txt" --action render
   ```

3. **Repeated argument**: Use `--input` multiple times to specify each file.

   ```bash
   > render_images.py --input file1.md --input file2.md --input file3.md --action render
   ```

**Notes**:
- When processing multiple files, rendering is always done in-place
  - The `-o` option causes an error when used together with multiple files
  - Each file stores its images in its own `<file>.figs` dir, so `--dst_dir`
    causes an error too
- `run_latex.py` renders all the `.tex` files of a paper with one call, using the
  repeated `--input` argument
- The tool shows a progress bar when processing multiple files.
- All three methods are mutually exclusive: you can only use one at a time.
- The single `-i` option works for processing one file.

### Batch Rendering

- All the Graphviz, SVG, TikZ, and LaTeX diagrams of all the input files are
  rendered in a single container, so that the container starts only once
  - With only Graphviz and SVG diagrams, the container uses a small image
  - With at least one TikZ or LaTeX diagram, the container uses a TeX Live
    image for all the diagrams. Its Graphviz version is older, so adding a TikZ
    diagram can change the layout of the Graphviz diagrams
- Mermaid and PlantUML diagrams use their own containers, one per diagram
- `--num_threads` renders the diagrams of the batch in parallel, in the same
  container: `serial` (default), `-1` for all the CPUs of the container, or a
  positive number
  ```bash
  > render_images.py -i doc.md --action render --num_threads -1
  ```
  - `run_latex.py` accepts the same option
- A `<image>.hash` file next to each image records what the image was rendered
  from (e.g., code, format, DPI, container image)
  - A diagram is rendered again only if its image is missing or the hash changed
  - No container starts if all the images are up to date
  - `--dockerized_force_rebuild` renders all the diagrams again
- The files are written only after all the diagrams are rendered
  - If some diagrams fail, the others are still rendered, the error lists every
    failed diagram, and no input file is rewritten
  - The work dirs, with the logs, are kept under `tmp.render_images/`

### Vector PDF Figures

- For `.tex` files, diagrams can be rendered as vector PDF figures, which make
  `pdflatex` faster and the PDF smaller
  ```bash
  > render_images.py -i paper.tex --action render --output_format pdf
  > run_latex.py --input paper.tex --image_format pdf
  ```
- The default is `png`
- The option rewrites the image paths in the `.tex` files, so a following run
  without it changes them back to `png`
- Graphviz diagrams go through SVG and `rsvg-convert`, which lays out the text,
  so labels can move slightly compared to PNG
- `--dpi` has no effect
- Mermaid, PlantUML, and AI images don't support `pdf`
