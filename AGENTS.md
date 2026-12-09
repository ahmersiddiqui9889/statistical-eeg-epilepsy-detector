# Report Generation Rules

## Notebooks

- Never read `.ipynb` files with the standard file reader.
- Always call `extract_notebook` first.
- Save extracted plots and notebook assets into `report/figures/nb/`.
- Inspect the text summary returned by `extract_notebook` rather than dumping notebook JSON or base64 image data into context.

## Draw.io Diagrams

- Write uncompressed `.drawio` XML files into `report/figures/drawio/` for system architectures, signal-processing pipelines, and block diagrams.
- Always render diagrams to cropped PDF files for LaTeX with `render_drawio` before including them in the report.
- If `render_drawio` is unavailable, use the configured draw.io export tool with PDF output and record that substitution.

## LaTeX

- Use the following graphics path declaration in `report/main.tex`:

  ```latex
  \graphicspath{{figures/nb/}{figures/drawio/}}
  ```

- Prefer `booktabs` for tables.
- Prefer `amsmath` for equations.

## Verification

- After editing any `.tex` file, run `build_latex`.
- Resolve all LaTeX compilation errors before finishing.
