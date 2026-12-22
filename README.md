# FrameForge Studio

A pre-production workspace for AI filmmakers. Start with an idea, set the runtime, fix your characters and places, build a storyboard, check it, and copy out prompts for a text-to-video model.

It runs entirely in the browser. By default it uses a built-in offline generator, so it needs no API key and no network.

## Setup

You need Node.js 22 or later.

```bash
npm install
```

```bash
npm run dev
```

Then open the address Vite prints, normally http://localhost:5173.

| Command | What it does |
| --- | --- |
| `npm test` | Runs the unit tests once |
| `npm run test:watch` | Runs them on every change |
| `npm run typecheck` | Type checks without building |
| `npm run build` | Type checks, then builds static files into `dist/` |
| `npm run preview` | Serves the build locally |

`dist/` uses relative paths, so any static host or sub-folder works.

## What's inside

- **Ideas.** Genre, tone, audience and an optional seed keyword give 3 to 5 concepts. Promoting one fills in your story. If the Bible is empty, it also adds a starter character and location.
- **Pacing.** Pick a runtime from 5 seconds to 15 minutes and an aspect ratio. Shot count and lengths are worked out for you and always add up to the target. Changing a shot's length locks it, and **Rebalance** shares the remaining time among the others.
- **Bible.** Character and location cards. With **Lock in prompts** on, each card's exact wording goes into every shot that uses it. With it off, only the name does.
- **Storyboard.** Drag shots or use the arrow buttons, then duplicate, delete or add. Prompt Doctor comments on each card as you type.
- **Safety.** Flags risky wording in shots and Bible cards, shows before and after, and rewrites it.
- **Export.** Clean prose, numbered list, Markdown script or JSON storyboard, to copy or download.

Work saves to this browser automatically. **Save project file** makes a backup you can open again later. The JSON storyboard is for other tools and can't be re-imported.

## Project structure

```
src/
  types/        Shared data types
  data/         Content you can edit without touching logic
    options.ts      Genres, tones, presets, shot sizes
    concepts.ts     Offline generator templates
    policyRules.ts  Safety rules and benign phrases
  lib/          Pure logic, no React
    ai/             Provider layer
    sanitizer.ts    Policy scan and safe rewrite
    linter.ts       Prompt Doctor
    pacing.ts       Shot count and time allocation
    promptBuilder.ts, exporters.ts, storage.ts, review.ts, project.ts, diff.ts
  components/   React UI and the project store
```

## Connecting a real model

### From the app

Open **AI settings** in the top bar:

- **Anthropic** works with the Claude API or any endpoint that speaks the Messages format. The default model is `claude-opus-5-6`, which requires 30-day data retention on your organization. If yours has zero data retention, enter `claude-opus-5-5` instead. On the official API, supported models use server-side fallbacks, so a request one model declines can be retried on another.
- **OpenAI-compatible** works with OpenAI, OpenRouter, Ollama, LM Studio and similar. Enter the base URL and a model name. The key is optional for local servers.

The endpoint has to accept requests from a browser (CORS). For Ollama, set `OLLAMA_ORIGINS` to the app's address.

### In code

Every provider implements one interface, in `src/lib/ai/types.ts`:

```ts
interface AIProvider {
  generateConcepts(input: IdeaInput, signal?: AbortSignal): Promise<Concept[]>;
  draftShots(project: Project, durations: number[], signal?: AbortSignal): Promise<ShotDraft[]>;
}
```

To add one:

1. Create `src/lib/ai/yourProvider.ts`. `prompts.ts` already has the prompts, JSON schemas and response validation; `openai.ts` is a short example that uses them.
2. Add its id to `ProviderId` in `types.ts`, and its saved settings in `settings.ts`.
3. Register it in `src/lib/ai/index.ts`, in both `PROVIDERS` and `createProvider`.

### API keys

Keys stay in session storage and are forgotten when the tab closes, unless you tick **Remember keys on this device**, which moves them to local storage unencrypted. They are never written to project files or exports.

This suits one person using their own key. **If you host the app for other people, don't ship a key in it.** Put a small server in between that holds the key, and point the base URL at that server.

## Tuning the checks

Both checkers are rule-based and deterministic: the same text always gives the same result, with no model involved.

**Safety rules** are in `src/data/policyRules.ts`. Each has a pattern, a severity for Standard and Broadcast Safe, a reason and a rewrite. Matching works on whole words, so "Essex" and "assassin" are ignored. Two further steps cut false alarms:

- `BENIGN_PHRASES` lists harmless uses, such as "naked eye", "blood moon" and "kill the lights". If you hit a false positive, add the phrase here and a line to the benign list in `sanitizer.test.ts`.
- Exclusions such as "no blood", and anything in a shot's Avoid field, are only a notice and are never rewritten.

Rewrites change what is shown ("stabs" becomes "lunges at") rather than disguising it. Some findings have no automatic rewrite, including any sexual wording in a shot that involves a minor.

**Prompt Doctor** is in `src/lib/linter.ts`. It uses word lists, not a language parser, so unusual phrasing can slip past or be flagged by mistake.

## Limits

- The safety check is a guide. It covers English only, it knows only the terms in its list, and each video platform applies its own policy.
- Offline concepts are filled-in templates. Seed keywords work best as a single object, such as "lighthouse" or "red umbrella".
- The app holds one project at a time. Save a project file before starting another.
