# Answer time on the CPU (O1, R-12)

**Why:** the spike measured 15.4 s for Llama-3.1-8B on a Mac with an M3 Pro chip ([model selection spike](../spikes/model-selection-spike.md), "Answer time on one team computer"). Reviewer 3 asked whether that time really came from the CPU only, because Apple silicon shares its memory between the CPU and the GPU. The spike set `num_gpu` 0 but did not check where the model was loaded.

**What [`src/answer_time.py`](../../src/answer_time.py) measures:** the time the answer model needs for each of the 30 `val` questions. O1 asks for a median of at most 60 s. The prompt and settings are those of the RAG service (KAN-122): `prompts/answer.yaml`, filled as `rag/app/prompt.py` does it, and the model and options of `rag/app/config.py` (`llama3.1:8b-instruct-q4_K_M`, temperature 0, at most 300 tokens, context window 4,096). The script does not import `rag/`, so it also runs without the demo code. Each question gets the 8 chunks the search retrieved for it in the Sprint 2 baseline (`answers/val-with-retrieval-chunks.jsonl`). Retrieval time is not included.

**How the CPU is checked:** after loading the model, in the middle of the run and at the end, the script asks Ollama where the model is (`/api/ps`). With `--device cpu` it stops if any part of the model is in GPU memory (`size_vram` > 0). The evidence is saved with the results:
- `ollama-ps.json`: Ollama's raw answers at these three moments, with `size` (the model's memory) and `size_vram` (the part in GPU memory; 0 = CPU only)
- `summary.json` → `evidence`: the three `size_vram` values and, for the Ollama app on the Mac, the lines of its log (`~/.ollama/logs/server.log`) written while loading that say how many layers went to the GPU
- a run with `--device gpu` for contrast: there `size_vram` is above 0 and the reading speed (tokens/s) is much higher

## Run

From the repository root, with the packages of `requirements.txt` (only `pyyaml` is needed). Keep the Mac plugged in, close heavy apps, and run only one measurement at a time.

**1. The `ollama` container (how the system runs, CPU only, also on a Mac).** The container of `docker-compose.yml` publishes no port, so start the same image with the same model volume on port 11435:

```bash
docker compose stop                       # so the model is not loaded twice
docker run -d --rm --name eliza-ollama-time -p 127.0.0.1:11435:11434 \
  -v eliza_ollama-models:/root/.ollama ollama/ollama:0.40.15
docker exec eliza-ollama-time ollama pull llama3.1:8b-instruct-q4_K_M   # only if the volume does not have it yet
python src/answer_time.py --url http://localhost:11435 --label docker
docker stop eliza-ollama-time
```

The result depends on the CPUs and memory given to Docker (Docker Desktop → Settings → Resources). The script saves them with the results.

**2. The Ollama app on the Mac, CPU only (`num_gpu` 0), as in the spike:**

```bash
ollama pull llama3.1:8b-instruct-q4_K_M   # once
python src/answer_time.py
```

**3. For comparison, the same with the GPU (Metal):** `python src/answer_time.py --device gpu`

Other options: `--ids A-01 D-08` runs only some questions. `--cold` reloads the model before every question, so no part of the prompt comes from Ollama's cache; this is stricter but slower.

## Results

Saved in `answer-time/<date>_<label>/`:
- `answers.csv`: for each question, the answer time, the tokens read and written with their speeds, whether the 300-token limit was hit, and the answer
- `summary.json`: median, mean, p90, minimum and maximum, loading time, where the model was placed (for example `100% CPU`), Ollama version, CPU, RAM, Docker resources, whether O1 is met, and the evidence above
- `ollama-ps.json`: the raw `/api/ps` answers

A second run with the same label on the same day replaces the folder.

## k = 8 and k = 10 on the CPU (30/11/2026, KAN-163, E3)

E3 found the same O2 (a) for k = 8 and k = 10 (20/21) and no verdict sentence with k = 10 ([E3 card](../../Markdown%20Template/12-experiment-cards/E3-number-of-chunks.md)). Before `config/rag.yaml` is changed, the answer time of both was measured on the CPU, with the chunks E3 retrieved for each `val` question (`--answers answers/e3-k8-val.jsonl` and `answers/e3-k10-val.jsonl`), the current answer prompt (`prompts/answer.yaml`) and the answer model of `config/rag.yaml` (`--model hf.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF:Q4_K_M`), with the Ollama app on the Mac, CPU only (`num_gpu` 0):

```bash
python src/answer_time.py --label app-cpu-k8  --answers docs/eval/answers/e3-k8-val.jsonl  --model hf.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF:Q4_K_M
python src/answer_time.py --label app-cpu-k10 --answers docs/eval/answers/e3-k10-val.jsonl --model hf.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF:Q4_K_M
```

| k | Median | Mean | p90 | Max | Median prompt tokens | Answers cut at 300 tokens | Over 60 s |
|---|---|---|---|---|---|---|---|
| 8 ([`2026-11-30_app-cpu-k8`](answer-time/2026-11-30_app-cpu-k8/summary.json)) | 18.4 s | 19.4 s | 26.6 s | 33.8 s | 1,600 | 7 of 30 | none |
| 10 ([`2026-11-30_app-cpu-k10`](answer-time/2026-11-30_app-cpu-k10/summary.json)) | 22.5 s | 22.8 s | 31.4 s | 41.1 s | 1,806 | 7 of 30 | none |

Computer: MacBook Pro (Apple M3 Pro, 6 performance and 6 efficiency cores, 36 GB RAM), macOS 26.7.3, on mains power. `size_vram` was 0 after loading, in the middle and at the end of both runs, so no part of the model was in GPU memory.

Both meet the answer-time limit (median at most 60 s, O1). k = 10 adds about 4 s to the median (+22 %), because the prompt is about 200 tokens longer. The times are longer than on 17/11/2026 (median 13.1 s, Sprint 2 prompt) because the current prompt makes the answers about twice as long (median 186 against 92 answer tokens, in the summary-then-conditions format) and the prompt itself is longer (median 1,600 against 1,154 prompt tokens). This run is for the choice of k; the measurement of KAN-163 itself is made on the frozen D8 `val` questions, on the pilot computer, with the chosen k.

## Frozen D8 `val` questions, prompt v4, k = 10 (01/12/2026, KAN-163)

The measurement for D9 criterion 7 and TC-21.5: on the pilot computer ([Sprint 3 welcome page](../../Markdown%20Template/05-sprint-3/README.md)), with the system of commit `9e24fc1` (prompt v4 of `prompts/answer.yaml`, k = 10 as in `config/rag.yaml`, the answer model of `config/rag.yaml`), the Ollama app, CPU only (`num_gpu` 0). The 42 `val` questions of D8 (fingerprint `79c25009c604`, as in KAN-179 and KAN-180) get the 10 chunks retrieved for them in KAN-179 (`answers/kan179-k10-seed42-val.jsonl`); follow-up questions get their earlier question, as in the service:

```bash
python src/answer_time.py --label app-cpu-k10-v4 --answers docs/eval/answers/kan179-k10-seed42-val.jsonl --model hf.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF:Q4_K_M
```

| Run | Questions | Median | Mean | p90 | Max | Median prompt tokens | Answers cut at 300 tokens | Over 60 s |
|---|---|---|---|---|---|---|---|---|
| [`2026-12-01_app-cpu-k10-v4`](answer-time/2026-12-01_app-cpu-k10-v4/summary.json) | 42 | **24.3 s** | 25.7 s | 34.5 s | 50.4 s | 2,442 | 9 of 42 | none |

`size_vram` was 0 after loading, in the middle and at the end, and the Ollama log reports 0 of 33 layers on the GPU, so the model ran on the CPU only. **The median, 24.3 s, is below the answer-time limit of 60 s** (design document, section 2; O1, R-12). The maximum, 50.4 s, is the first question (`A-01`), which read its prompt at half the speed of the others (80 against about 170 tokens/s) and wrote the full 300 tokens; the next slowest is 40.3 s. On the 30 v1 questions of the 30/11 run, the median is 23.0 s (22.5 s on 30/11 with the earlier prompt): the prompt of v4 is longer (median 2,375 against 1,806 prompt tokens), but the answers are shorter (median 174 against 217 answer tokens). The times are those of the answer model only; the search (bge-m3 and BM25) is not included.

