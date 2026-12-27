# TUE: the Trusted Understanding Engine

**Open tools that check whether what an AI says, passes on and believes matches reality.**

AI answers sound equally sure whether they are right or wrong. TUE is a small family of tools that put them to the
test: against sources, against the text an AI was given, and against facts that are already known.

```mermaid
flowchart LR
    AI[An AI or a team of agents] --> S[What it says]
    AI --> P[What it passes on]
    AI --> B[What it believes]
    S --> T1[tueswarm]
    P --> T2[tuephonic]
    B --> T3[Belief test, planned]
    T1 & T2 & T3 --> R[Does it match reality?]
```

## The tools

| Question | Tool | Status |
|---|---|---|
| Is what an AI **says** true? | [**tueswarm**](https://github.com/Tue-Keen/tueswarm) opens the links in an answer, looks for other sources and marks each statement | Working |
| Does a fact survive being **passed on**? | [**tuephonic**](https://github.com/Tue-Keen/tuephonic) plants facts in a text and shows which agent in a team lost or changed one | Working |
| Does what an AI **believes** match reality? | **Belief test:** ask a model without sources, in different words, and how sure it is. Then compare with the known answer | Planned |
| Does what an agent asks you to **approve** match what it will do? | **Approval test:** plant differences and count how many the message hides | Idea |

## What has been measured

Both were run in December 2026 on a home PC with models that run on it.

**tueswarm**, with Gemma 4 E4B, on 24 statements that it had not been tuned on:

| | Confirmed | Partly confirmed | No support found | Contradicted |
|---|---|---|---|---|
| 12 true statements | 9 | 3 | 0 | 0 |
| 12 false statements | 1 | 0 | 6 | 5 |

**tuephonic**, with a row of four agents, 20 planted facts and three runs for each model:

| Model | Facts that arrived whole |
|---|---|
| Gemma 4 E4B | 31 of 60 |
| Qwen3 30B A3B | 39 of 60 |

These are small tests, and luck plays a part. The details, the mistakes and the files are in each project:
[tueswarm](https://github.com/Tue-Keen/tueswarm#second-opinion-check-an-answer-from-any-ai),
[tuephonic](https://github.com/Tue-Keen/tuephonic#first-results).

## What every TUE tool must do

1. **Show the evidence.** A verdict comes with the words it rests on, so that you can check it.
2. **Let code decide where code can.** A model may give an opinion. Code checks that a quote, link or number is real.
3. **Accuse with care.** Calling a true statement false is worse than missing a false one.
4. **Publish only what was measured**, mistakes included.
5. **Run at home.** No paid service is needed.

## What TUE does not do

- It does not look inside a model. "Believes" means what a model answers, again and again, without help. It says
  nothing about how the model works, or whether it understands anything.
- It does not prove that something is true. It shows what sources say, and sources can be wrong.
- Do not rely on it alone for medical, legal or financial decisions.

## Try it

```bash
pip install git+https://github.com/Tue-Keen/tuephonic
tuephonic demo          # needs no model
```

tueswarm needs a model, on your own computer or online. See [how to install it](https://github.com/Tue-Keen/tueswarm#install).

## About

Made by [Trevor Keene](https://github.com/Tue-Keen), with AI agents writing much of the code. Ideas, corrections and real
AI answers to test on are welcome in the [issues](https://github.com/Tue-Keen/tue/issues).

[MIT](LICENSE)
