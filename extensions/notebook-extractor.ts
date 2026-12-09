import fs from "node:fs";
import path from "node:path";
import type { ExtensionAPI } from "@mariozechner/pi-coding-agent";
import { Type } from "typebox";

type NotebookOutput = {
  output_type?: string;
  name?: string;
  text?: string | string[];
  data?: Record<string, unknown>;
};

type NotebookCell = {
  cell_type?: string;
  source?: string | string[];
  outputs?: NotebookOutput[];
};

function asText(value: unknown): string {
  if (Array.isArray(value)) return value.join("");
  return typeof value === "string" ? value : String(value ?? "");
}

function safeName(value: string): string {
  return value.replace(/[^a-zA-Z0-9._-]+/g, "_").replace(/^\.+$/, "_");
}

function writeDataFile(
  value: unknown,
  dataDir: string,
  baseName: string,
  cellIndex: number,
  outputIndex: number,
  mimeType: string,
): string {
  const extension =
    mimeType === "application/json"
      ? "json"
      : mimeType === "text/csv"
        ? "csv"
        : mimeType === "text/html"
          ? "html"
          : "txt";
  const filePath = path.join(
    dataDir,
    `${baseName}_cell${cellIndex}_output${outputIndex}.${extension}`,
  );
  const content = extension === "json" ? JSON.stringify(value, null, 2) : asText(value);
  fs.writeFileSync(filePath, content, "utf8");
  return filePath;
}

export default function (pi: ExtensionAPI) {
  pi.registerTool({
    name: "extract_notebook",
    description:
      "Extract markdown, code, text outputs, tables, and figures from a .ipynb file. " +
      "Each notebook gets its own folder under outputDir, and binary/large outputs are saved there.",
    parameters: Type.Object({
      notebookPath: Type.String({ description: "Path to the .ipynb file" }),
      outputDir: Type.Optional(
        Type.String({
          description:
            "Root directory for extracted notebook folders (default: report/figures/nb)",
        }),
      ),
    }),
    async execute(_id, { notebookPath, outputDir }) {
      const notebookFile = path.resolve(notebookPath);
      const rootDir = path.resolve(outputDir || "report/figures/nb");
      const raw = fs.readFileSync(notebookFile, "utf8");
      const notebook = JSON.parse(raw) as { cells?: NotebookCell[] };
      const baseName = safeName(path.basename(notebookFile, ".ipynb"));
      const notebookDir = path.join(rootDir, baseName);
      const figuresDir = path.join(notebookDir, "figures");
      const dataDir = path.join(notebookDir, "data");
      fs.mkdirSync(figuresDir, { recursive: true });
      fs.mkdirSync(dataDir, { recursive: true });

      const summary: string[] = [];
      const fence = "```";
      let figureCount = 0;
      let dataCount = 0;

      for (const [cellIndex, cell] of (notebook.cells || []).entries()) {
        const source = asText(cell.source);
        if (cell.cell_type === "markdown") {
          summary.push(`### Cell ${cellIndex} (Markdown)\n${source}`);
          continue;
        }

        summary.push(`### Cell ${cellIndex} (Code)\n${fence}python\n${source}\n${fence}`);

        for (const [outputIndex, output] of (cell.outputs || []).entries()) {
          if (output.text) {
            const text = asText(output.text);
            summary.push(`**Stdout:**\n${fence}\n${text.slice(0, 1500)}\n${fence}`);
          }

          const data = output.data || {};
          const png = data["image/png"];
          if (png !== undefined) {
            figureCount++;
            const figurePath = path.join(
              figuresDir,
              `${baseName}_cell${cellIndex}_fig${figureCount}.png`,
            );
            const base64 = asText(png).replace(/\s/g, "");
            fs.writeFileSync(figurePath, Buffer.from(base64, "base64"));
            summary.push(`**Saved Figure:** \`${figurePath}\``);
          }

          const svg = data["image/svg+xml"];
          if (svg !== undefined) {
            figureCount++;
            const figurePath = path.join(
              figuresDir,
              `${baseName}_cell${cellIndex}_fig${figureCount}.svg`,
            );
            fs.writeFileSync(figurePath, asText(svg), "utf8");
            summary.push(`**Saved Figure:** \`${figurePath}\``);
          }

          for (const mimeType of ["application/json", "text/csv", "text/html"] as const) {
            const value = data[mimeType];
            if (value === undefined) continue;
            dataCount++;
            const dataPath = writeDataFile(
              value,
              dataDir,
              baseName,
              cellIndex,
              outputIndex,
              mimeType,
            );
            const label = mimeType === "text/csv" ? "Saved Table" : "Saved Data";
            summary.push(`**${label}:** \`${dataPath}\``);
            if (mimeType === "text/csv" || mimeType === "text/html") {
              summary.push(`**Table preview:**\n${fence}\n${asText(value).slice(0, 1500)}\n${fence}`);
            }
          }
        }
      }

      summary.unshift(
        `**Notebook:** \`${notebookFile}\``,
        `**Extraction folder:** \`${notebookDir}\``,
        `**Figures:** ${figureCount} | **Data files:** ${dataCount}`,
      );

      return { content: [{ type: "text", text: summary.join("\n\n") }] };
    },
  });
}
