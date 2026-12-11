# Caveman mode, tested

Does "talk like a caveman" actually make LLM calls cheaper? This repo measures it with real token counts from the API, then puts the saving next to the one that usually matters more: input tokens.

It compares three prompt styles on the same 30 grade-school maths questions (GSM8K):

| Style | What changes |
|---|---|
| Normal | Plain instructions, plain question. |
| Caveman answer | The model is told to answer in caveman style. This squeezes the **output**. |
| Caveman prompt | The question itself is squashed into caveman words before sending. This squeezes the **input**. |

Each answer is graded against the dataset's gold number, and tokens come from the provider's own usage report, not an estimate.

## Screen recordings

1. **Live run on the author's own machine** ([docs/live-run-recording.mp4](docs/live-run-recording.mp4), [direct download](https://github.com/pavankalyan-Maturi/caveman-token-test/raw/main/docs/live-run-recording.mp4)), about 50 seconds, one take. Windows PowerShell: the 16 tests pass, then a live run makes 9 real calls to Claude Haiku 5.5 and prints the table, then the pooled summary of the saved full runs. The video was reduced in size for GitHub (smaller frame size, 15 frames per second, silent audio track removed); nothing was cut.
2. **Fresh-clone run** ([docs/demo-recording.mp4](docs/demo-recording.mp4)), about 1 minute, one unedited take in a clean Linux container. It starts from `git clone`, runs the tests, shows the commits made by the real API runs, opens one raw result, then prints the summary and the bill calculator. The commands are typed by [docs/record_demo.sh](docs/record_demo.sh) so the take is repeatable.

## Results (real runs, December 2026)

Claude Haiku 5.5, 3 full runs of 30 questions, plus Claude Sonnet 5.5, 1 run. Thinking was turned off so only the visible answer is counted. Total API spend for all 360 calls: about 15 cents.

```
claude-haiku-5-5: 3 run(s), 30 questions per style per run
Style                                 Accuracy   Out tok/run (range)   Output     Cost
--------------------------------------------------------------------------------------
Normal                                 87/90     3,822 (3,775-3,884)      +0%      +0%
Caveman answer (output squashed)       87/90     2,389 (2,343-2,414)     -37%     -29%
Caveman prompt (input squashed)        79/90     5,667 (5,320-6,144)     +48%     +38%

claude-sonnet-5-5: 1 run(s), 30 questions per style per run
Style                                 Accuracy   Out tok/run (range)   Output     Cost
--------------------------------------------------------------------------------------
Normal                                 29/30     3,445 (3,445-3,445)      +0%      +0%
Caveman answer (output squashed)       29/30     2,342 (2,342-2,342)     -32%     -24%
Caveman prompt (input squashed)        29/30     5,360 (5,360-5,360)     +56%     +43%
```

What this shows:

1. **Caveman answers work, a bit.** About a third fewer output tokens, same accuracy, roughly a quarter cheaper per call. The three Haiku runs agree closely (output 2,343 to 2,414 tokens).
2. **Squashing the prompt backfires.** It saves about 18% of input tokens, but the model then writes longer answers to make sense of the garbled question, so the call costs about 40% more. On Haiku it also lost accuracy (79/90 against 87/90). This matches the direction reported in the CAVEWOMAN paper (input compression raised cost while output compression cut it).
3. **In an agent, the per-call saving shrinks.** These maths calls are almost all output. A coding agent step is mostly input. Run the bill calculator:

```
$ uv run python -m caveman.bill
One agent step: 20,000 tokens in, 500 out ($2.0/M in, $10.0/M out)

Change                                             Cost/step   Saving
Nothing (baseline)                                   $0.0450     0.0%
Caveman answers (65% fewer output tokens)            $0.0418     7.2%
Prompt caching (90% of input read from cache)        $0.0126    72.0%
Both                                                 $0.0094    79.2%

Input is 89% of the baseline cost.
Caching assumes cache reads at 0.1x the input price and ignores the one-time cache write (1.25x).
Claude Sonnet 5.5 and Opus 5.5 charge 0.05x for cache reads; try --cache-read 0.05.
```

Even granting the popular "65% fewer output tokens" claim, caveman answers save about 7% of an agent step, while prompt caching saves about 72%. Input and output prices are Claude Sonnet 5.5 list prices; change them with `--input-price` and `--output-price`. Caching uses the general 0.1x cache-read rate. Sonnet 5.5 itself charges only 0.05x, so with `--cache-read 0.05` caching saves 76% and both together 83%.

A real example of how the squashed prompt loses meaning (question gsm8k-test-51):

- Original: "Tom's ship can travel at 10 miles per hour. He is sailing from 1 to 4 PM. He then travels back at a rate of 6 mph. How long does it take him to get back?"
- Squashed: "Tom's ship travel 10 miles per hour sailing 1 4 PM travels back rate 6 mph How long take him get back?"
- Haiku read "1 4 PM" as 4 hours out, answered 6.67 instead of 5, and added a paragraph asking for clarification.

## Setup

You need Python 3.10 or newer and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/pavankalyan-Maturi/caveman-token-test
cd caveman-token-test
uv sync
uv run pytest          # 16 tests, no API key needed
```

The tests use a fake offline model, so they are free and check the pipeline, grading, prompt squashing and the bill arithmetic (including the numbers above).

## Running it yourself

**Look at the committed results (free):**

```bash
uv run python -m caveman.summary                    # all runs, pooled
uv run python -m caveman.report results/claude-haiku-5-5_run1.jsonl   # one run
uv run python -m caveman.bill --input-tokens 50000 --output-tokens 800
```

**New run with Claude (30 questions costs under 1 cent on Haiku 5.5 and about 13 cents on Sonnet 5.5):**

```bash
export ANTHROPIC_API_KEY=...          # or run: ant auth login
uv run python -m caveman.run --model claude-haiku-5-5 -n 30
```

**New run on a local model with Ollama (free):**

```bash
ollama pull qwen2.5:7b
OPENAI_BASE_URL=http://localhost:11434/v1 uv run python -m caveman.run --provider openai --model qwen2.5:7b -n 30
```

Any OpenAI-compatible endpoint works the same way. This path is unit-tested against a stub client, but I did not run it against a real Ollama model for this submission. Cost is shown only for models with a known list price; token counts are always shown.

**Run it in GitHub Actions** (this is how the results above were made): add `ANTHROPIC_API_KEY` as a repository secret, set the models in `experiment.json`, and push a commit whose message contains `[run-experiment]`. The workflow runs the experiment, writes the log to `results/experiment_log.txt` and commits the results back. Run logs are public under the Actions tab.

Each result line in `results/*.jsonl` keeps the exact message sent, the model's full answer, the number extracted, the gold number and both token counts, so every row can be checked by hand.

## What was tested

- 30 GSM8K test questions, picked with `random.seed(42)` from the 1,319 in the test set (ids are in the data file).
- Three styles, same questions, same max tokens (1,024), thinking off.
- Claude Haiku 5.5 three times, Claude Sonnet 5.5 once.
- 16 offline unit tests: prompt squashing, answer extraction, cost arithmetic (including both cache-read rates), the OpenAI-compatible provider against a stub, and the full pipeline with a fake model. They run on every push in GitHub Actions.
- I checked the one question every style "missed" (gsm8k-test-1309) against the original dataset. The gold label is wrong: its worked solution adds 400 where Sarah's 300 belongs, so the true total is 2,180 and all models answered 2,180. I left the label as published and flagged it in the summary. Counting it, Normal and Caveman answer are 30 out of 30 per run.

## The important limitation

These are short maths answers. The saving from caveman answers depends on how much of the call is output, and in real agent work (long code context in, short reply out) the output share is small, so the measured 24 to 29% per call becomes single digits per agent step. The CAVEWOMAN paper has the same scope limit. This demo does not measure caveman mode inside a real coding agent.

Smaller limits worth knowing:

- 30 questions per style is enough to see direction, not small differences.
- Current Claude models do not accept a temperature setting, so runs use default sampling. That is why Haiku was run three times; the spread is shown.
- The prompt squasher here is a simple word filter. A smarter compressor (for example LLMLingua) may lose less meaning.
- Prompt caching in the bill calculator is arithmetic from list prices, not a measured run.
- The Ollama and OpenAI-compatible path was checked only against a stub, not a live local model.

## Claims I did not verify myself

- "About 65% fewer output tokens" comes from the caveman skill's own README. My measurement on maths answers was 32 to 37%.
- The JetBrains benchmark result (86 tasks, about 8.5% saving) is reported by The New Stack (July 2026); I did not see the raw data.
- The CAVEWOMAN paper's numbers (arXiv 2606.24083) are taken from the paper, not reproduced, apart from the direction of the effect.

## Reused and new

Reused:

- GSM8K questions and gold answers from [openai/grade-school-math](https://github.com/openai/grade-school-math) (MIT licence).
- The caveman answer instruction is modelled on the idea in [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman); the wording here is my own and shorter.
- Anthropic and OpenAI Python SDKs, pytest, uv.
- List prices from Anthropic's pricing page (December 2026).

New in this repo: the three-way comparison, the prompt squasher, answer grading, the reports and summary, the agent bill calculator, the tests and the GitHub Actions setup that runs it with a stored key.

## Files

```
caveman/compress.py   the three prompt styles and the prompt squasher
caveman/providers.py  Claude, OpenAI-compatible (Ollama etc.), and a fake model for tests
caveman/run.py        runs the questions and saves one JSON line per call
caveman/grade.py      pulls the final number out of an answer
caveman/report.py     table for one results file
caveman/summary.py    table for all results files, repeats pooled
caveman/bill.py       cost of one agent step: caveman vs caching
caveman/pricing.py    list prices per million tokens
data/                 the 30-question sample
results/              real runs, committed by the workflow
tests/                offline tests
```
