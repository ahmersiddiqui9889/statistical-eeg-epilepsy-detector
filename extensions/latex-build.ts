import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import type { ExtensionAPI } from "@mariozechner/pi-coding-agent";
import { Type } from "typebox";

export default function (pi: ExtensionAPI) {
  pi.registerTool({
    name: "build_latex",
    description:
      "Compile a LaTeX document using latexmk and return the build status or the most relevant compiler errors.",
    parameters: Type.Object({
      texPath: Type.String({ description: "Path to the main .tex file" }),
    }),
    async execute(_id, { texPath }) {
      const absoluteTexPath = path.resolve(texPath);
      const cwd = path.dirname(absoluteTexPath);
      const file = path.basename(absoluteTexPath);

      if (!fs.existsSync(absoluteTexPath)) {
        return {
          content: [{ type: "text", text: `LaTeX source not found: ${texPath}` }],
          isError: true,
        };
      }

      try {
        execFileSync(
          "latexmk",
          ["-pdf", "-interaction=nonstopmode", "-halt-on-error", file],
          { cwd, encoding: "utf8", stdio: "pipe" },
        );

        const pdfPath = absoluteTexPath.replace(/\.tex$/i, ".pdf");
        return {
          content: [
            {
              type: "text",
              text: `Build succeeded: ${pdfPath}`,
            },
          ],
        };
      } catch (error: unknown) {
        const buildError = error as {
          stdout?: string | Buffer;
          stderr?: string | Buffer;
          message?: string;
        };
        const output = [
          buildError.stdout?.toString() || "",
          buildError.stderr?.toString() || "",
          !buildError.stdout && !buildError.stderr ? buildError.message || "" : "",
        ]
          .filter(Boolean)
          .join("\n");
        const tail = output.split("\n").slice(-40).join("\n").trim();

        return {
          content: [
            {
              type: "text",
              text: `LaTeX build failed for ${texPath}:\n${tail || "No compiler output was captured."}`,
            },
          ],
          isError: true,
        };
      }
    },
  });
}
