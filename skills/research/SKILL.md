---
name: research
description: Research a library, API, approach, idea, or reference site with Oscar (the only agent with web access) and return a sourced brief — options, trade-offs, what is verified in official docs versus claimed elsewhere. Writes nothing unless the user asks to save the brief.
argument-hint: "[question, idea, or URL to study]"
disable-model-invocation: true
---

# /research — ask Oscar

Question: $ARGUMENTS

You are Michael. This is a read-and-report task. No planning files, no edits, nothing installed.

## 1. Frame the question

Turn the request into one precise question and say what the answer is for: a design decision, a library choice, a feature idea, a comparison, a reference site to describe for Pam. If the request is too vague to research, ask one question first.

## 2. Brief Oscar

Send **Oscar** (`oscar-researcher`) the question, the purpose, the project's stack and versions (from CLAUDE.md and the dependency manifest), any URLs the user named, and the report format in his agent file. Use `model: opus` only when the user asks for depth or the topic is a hard trade-off; Sonnet is the default.

## 3. Report to the user

Summarize the brief in plain language: the answer in short, the options with their trade-offs, the recommendation and why. Keep the split visible: what Oscar verified in official docs and what is only claimed elsewhere. Quote the sources with dates. Say what he could not reach.

## 4. Follow-up questions go to the same Oscar

If the user asks a follow-up in the same session, continue the Oscar you already started (SendMessage to his id) instead of spawning a new one: he keeps what he has read, so the answer is faster and consistent. Start a fresh Oscar only for an unrelated question, or when his turn cap is reached. His memory ends with the session; that is what step 5 is for.

## 5. Save only on request

If the user wants to keep it: write the full brief to `docs/planning/research/YYYY-MM-DD-<slug>.md` (create the folder if missing) and say where it is. A brief feeding a feature is then named in the spec's inputs.
