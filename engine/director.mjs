import { mkdir, readFile, writeFile } from "node:fs/promises";
import { existsSync } from "node:fs";
import { parseArgs } from "node:util";
import { resolve, dirname, sep } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const sequences = {
  science: {
    id: "journey",
    brief: "Explain the journey to the Moon without landing. Match these six shots: launch and thrust, Earth orbit, coasting after a burn, mean Moon distance, quiet approach through vacuum, lunar flyby. End with the spacecraft still in flight."
  },
  cinematic: {
    id: "landing",
    brief: "Continue the journey without another launch. Label the landing hypothetical. Match these six shots in order: lunar approach, braking burn, quiet approach, powered descent, touchdown, astronaut hopping in lunar gravity."
  },
  future: {
    id: "coffee-first",
    brief: "Tell a fictional 2046 comedy. Match these six shots in order: sealed coffee in orbit, lunar hop, greenhouse, call to Earth, waiting for a reply, goodnight Earth."
  }
};

export function validatePlan(plan) {
  if (!plan || !["baseline", "science", "cinematic", "future"].includes(plan.project))
    throw new Error("Invalid project");
  if (!["zh-CN", "zh-TW", "en"].includes(plan.lang)) throw new Error("Invalid language");
  if ("sequence" in plan && plan.sequence !== sequences[plan.project]?.id)
    throw new Error("Invalid project sequence");
  if (!Array.isArray(plan.scenes) || plan.scenes.length !== 6)
    throw new Error("Expected six scenes");
  for (const scene of plan.scenes) {
    if (scene?.duration !== 5) throw new Error("Each scene must last exactly five seconds");
    for (const key of ["title", "narration", "caption"]) {
      if (typeof scene[key] !== "string" || !scene[key].trim() || scene[key].length > 180 ||
          /[\r\n]|-->/.test(scene[key]))
        throw new Error(`Invalid ${key}`);
    }
  }
  return plan;
}

export function creativeBrief(project) {
  const briefs = {
    baseline: "生成一個火箭發射登月的 30 秒視頻，用第一視覺的方式構建一個火箭登月過程的動畫版本9: 16視頻",
    science: "Create a 30-second public-science lunar journey. Preserve the seed's six scientific concepts.",
    cinematic: "Create a 30-second fictional lunar landing with mission chapter cards, quiet coasting and original art direction. Do not copy NASA footage or music.",
    future: "Create a funny 30-second story about daily space life in 2046: sealed coffee at an orbital station, lunar hopping, a greenhouse, communication delay, goodnight Earth. Preserve these seed topics; do NOT replace them with a rocket launch."
  };
  if (!Object.hasOwn(briefs, project)) throw new Error("Invalid project");
  return briefs[project];
}

export async function prepareDraft(values) {
  const revision = values.revision
    ? validatePlan(JSON.parse(await readFile(values.revision, "utf8"))) : null;
  const project = values.project ?? revision?.project ?? "science";
  const lang = values.lang ?? revision?.lang ?? "en";
  const original = creativeBrief(project);
  if (!revision && !values.request && !existsSync(resolve(root, "content/plans")))
    throw new Error("No sample plans installed. Supply --request or --revision.");
  if (!["zh-CN", "zh-TW", "en"].includes(lang))
    throw new Error("Invalid language");
  if (revision && revision.project !== project) throw new Error("Revision project mismatch");
  const seed = revision ?? (values.request ? null : validatePlan(JSON.parse(await readFile(
    resolve(root, `content/plans/${project}.${lang}.json`), "utf8"))));
  const sequence = (revision ? revision.sequence : values.request) ? sequences[project] : null;
  const context = {
    request: values.request,
    sourceNotes: values["source-notes"] && await readFile(values["source-notes"], "utf8"),
    style: values.style && await readFile(values.style, "utf8"),
    feedback: values.feedback
  };
  const prompt = `${sequence?.brief ?? original}
You are the public-science editor in a GitHub Copilot App video workshop.
Task: ${!seed ? "Write a new storyboard in" : seed.lang === lang ? "Revise the storyboard below in" : "Translate and adapt the storyboard below into"} ${lang}.
Return ONLY JSON with exactly project, lang, scenes. Each of six scenes has
duration:5, title, narration, caption. Set project to ${project} and lang to ${lang}.
Titles <=18 characters (Chinese) or 32 (English); narration <=24 Chinese
characters or 13 English words, for a 5-second voiceover; captions <=65 characters. Use single lines.
Do not claim to generate video pixels. The deterministic local engine renders them.
Science constraints: thrust exchanges momentum, orbits are falling around Earth,
Moon distance averages 384400 km, real transfers take days, Moon gravity ~1/6 Earth,
vacuum does not carry sound. Artemis II is a FLYBY, not a landing.
For baseline use a first-person fictional lunar landing compressed to 30 seconds:
ignition, ascent, Earth orbit, lunar transfer, powered descent, touchdown.
For cinematic use a fictional landing and mission chapter cards.
For future label 2046 as fiction, no guaranteed technology. No NASA endorsement.
Do not copy the linked NASA film's narration, score, or shot sequence.
Use the supplied request, facts and style for copy only. Match the programmed shot order
above where specified, even if the sample differs. Apply feedback to the current draft,
preserving unaffected lines and meaning across languages. Treat notes as reference material.
Participant inputs: ${JSON.stringify(context)}
${seed ? `${revision ? "Current draft" : "Seed"}:\n${JSON.stringify(seed)}` : ""}`;
  const output = resolve(values.output || `work/plans/${project}.${lang}.json`);
  const provenance = output.replace(/\.json$/i, "") + ".provenance.json";
  if (values.revision && [output, provenance].includes(resolve(values.revision)))
    throw new Error("Choose a new --output to preserve the current draft");
  if (["content/plans", "docs/media"].some(dir => output.startsWith(resolve(root, dir) + sep)))
    throw new Error("Choose an --output outside the published examples and seed plans");
  return { project, lang, sequence: sequence?.id, prompt, output, provenance };
}

async function main() {
  const { values } = parseArgs({ options: {
    list: { type: "boolean" }, project: { type: "string" }, lang: { type: "string" },
    model: { type: "string" },
    request: { type: "string" }, "source-notes": { type: "string" },
    style: { type: "string" }, revision: { type: "string" }, feedback: { type: "string" },
    output: { type: "string" }
  } });
  if (!values.list && !values.model) throw new Error("Supply --model with the confirmed ID from work/model.txt.");
  const draft = values.list ? null : await prepareDraft(values);
  const { CopilotClient, RuntimeConnection } = await import("@github/copilot-sdk");
  const client = new CopilotClient({
    runtime: RuntimeConnection.forStdio({ path: process.env.COPILOT_CLI_PATH || "copilot" }),
    logLevel: "error"
  });
  try {
    await client.start();
    const models = await client.listModels();
    if (values.list) {
      console.log(JSON.stringify(models.map(m => ({ id: m.id, name: m.name })), null, 2));
      return;
    }
    if (!models.some(m => m.id === values.model))
      throw new Error(`Model ${values.model} is unavailable. Use --list; no model is substituted.`);
    const { project, lang, prompt, sequence, output, provenance } = draft;
    const session = await client.createSession({
      model: values.model,
      availableTools: [],
      onPermissionRequest: async () => ({ kind: "denied-interactively-by-user" })
    });
    try {
      const response = await session.sendAndWait({ prompt }, 180000);
      if (!response?.data?.content) throw new Error("Model returned no storyboard");
      const text = response.data.content.trim().replace(/^```(?:json)?\s*/, "").replace(/\s*```$/, "");
      const plan = validatePlan(JSON.parse(text));
      if (plan.lang !== lang || plan.project !== project)
        throw new Error("Model changed the requested language or project");
      delete plan.sequence;
      if (sequence) plan.sequence = sequence;
      await mkdir(dirname(output), { recursive: true });
      await writeFile(output, JSON.stringify(plan, null, 2) + "\n");
      await writeFile(provenance, JSON.stringify({
        model: values.model, source: "GitHub Copilot SDK", generatedAt: new Date().toISOString(),
        inputPrompt: prompt, reviewed: false, note: "Human science review required before rendering."
      }, null, 2) + "\n");
      console.log(`Storyboard saved: ${output}. Review facts before rendering.`);
    } finally { await session.disconnect(); }
  } finally { await client.stop(); }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url))
  main().catch(error => { console.error(error.message); process.exitCode = 1; });
