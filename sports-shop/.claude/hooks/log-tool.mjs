#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const chunks = [];
for await (const chunk of process.stdin) {
  chunks.push(chunk);
}

const raw = Buffer.concat(chunks).toString("utf8").trim();
if (!raw) {
  process.exit(0);
}

const input = JSON.parse(raw);
const toolName = input.tool_name ?? "unknown";
const toolInput = input.tool_input ?? {};

const hookDir = path.dirname(fileURLToPath(import.meta.url));
const logPath = path.resolve(hookDir, "../../tool-log.txt");
const line = `${toolName} ${JSON.stringify(toolInput)}\n`;

fs.appendFileSync(logPath, line, "utf8");
process.exit(0);
