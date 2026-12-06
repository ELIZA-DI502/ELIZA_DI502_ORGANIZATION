# Spikes

Spike notes: short, timeboxed learning or research, one note per spike (course repository structure: `docs/spikes/`). The design decisions they support are recorded in the [System Architecture Design Document](../../Markdown%20Template/11-system-architecture-design-document.md).

From Sprint 2, every learning spike states what it changes in the product, and experiment setups are written in an experiment card in [`Markdown Template/12-experiment-cards/`](../../Markdown%20Template/12-experiment-cards/), not in the spike note (Sprint 1 review, comment 9).

## Sprint 1

| Note | What it is | Jira |
|---|---|---|
| [parsing-spike.md](parsing-spike.md), [parsing-chunks.csv](parsing-chunks.csv) | Splitting the consolidated text into Article paragraphs and Annex points | [KAN-56](https://yarengursoy.atlassian.net/browse/KAN-56) |
| [model-selection-spike.md](model-selection-spike.md), [model-selection-results.csv](model-selection-results.csv) | Choosing the answer model: open-source quantized models run on CPU | [KAN-57](https://yarengursoy.atlassian.net/browse/KAN-57) |
| [learning-yesim.md](learning-yesim.md) | Learning spike: Yeşim | [KAN-60](https://yarengursoy.atlassian.net/browse/KAN-60) |
| [learning-yaren.md](learning-yaren.md) | Learning spike: Yaren | [KAN-61](https://yarengursoy.atlassian.net/browse/KAN-61) |
| [learning-gozde-nur.md](learning-gozde-nur.md) | Learning spike: Gözde Nur | [KAN-62](https://yarengursoy.atlassian.net/browse/KAN-62) |
| [learning-kaan.md](learning-kaan.md) | Learning spike: Kaan | [KAN-63](https://yarengursoy.atlassian.net/browse/KAN-63) |

## Sprint 2

No spikes in Sprint 2. Following the Sprint 1 review (comment 9), the technical comparisons were run as experiments, not as spikes: the embedding model, the BM25 weight and the number of retrieved chunks are in the [baseline experiment card (E1)](../../Markdown%20Template/12-experiment-cards/E1-baseline.md) and design decisions [D13 and D14](../../Markdown%20Template/11-system-architecture-design-document.md), and the choice of benchmark questions is in [`docs/eval/benchmark-selection.md`](../eval/benchmark-selection.md).

## Sprint 3

No spikes in Sprint 3. As in Sprint 2, the technical comparisons were run as experiments, each with an experiment card and W&B runs: the answer prompt ([E2](../../Markdown%20Template/12-experiment-cards/E2-answer-prompt.md)), the number of chunks ([E3](../../Markdown%20Template/12-experiment-cards/E3-number-of-chunks.md)) and the search settings ([E4](../../Markdown%20Template/12-experiment-cards/E4-search-settings.md)).
