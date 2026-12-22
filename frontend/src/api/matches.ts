import { request } from "./client";
import type { Library, Input, Report } from "../types/match";

export const compare = (input: Input, signal: AbortSignal) =>
  request<Report>("matches", signal, JSON.stringify(input));
export const projects = (signal: AbortSignal) =>
  request<Library>("projects", signal);
export async function extract(file: File, signal: AbortSignal) {
  if (file.size > 2 * 1024 * 1024)
    throw new Error("Choose a file up to 2 MB, or paste your résumé.");
  const body = new FormData();
  body.append("file", file);
  const data = await request<{ text: string }>("resumes/extract", signal, body);
  return data.text;
}
