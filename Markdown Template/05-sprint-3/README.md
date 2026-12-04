# Sprint 3 Welcome Page

Welcome.

This is the main page of “Sprint 3” made by the ‘XXX’ team.

Present a brief summary of what is done in the 3rd sprint.

**Screenshot:** [the interface answering a question](interface-answering-a-question.png) (KAN-174).

## Pilot computer

Chosen on 30/11/2026 (KAN-163). The pilot (16/12–23/12/2026) and the final demo (30/12/2026) run on this computer ([Facilities & Resources](../03-project-canvas/09-facilities-and-resources.md) row 13).

| | |
|---|---|
| Computer | Kaan's MacBook Pro: Apple M3 Pro (6 performance and 6 efficiency cores), 36 GB RAM, on mains power |
| Operating system | macOS 26.7.3 |
| Software | Docker Desktop (12 CPUs and 8 GB RAM given to Docker), Python 3.12.2, Ollama app 0.40.17 |
| Answer model | Llama-3.1-8B-Instruct `Q4_K_M`, CPU only (C-05) |
| Measured system | Commit `9e24fc1` (01/12/2026): prompt v4, k = 10, the 42 frozen D8 `val` questions, CPU only: **median 24.3 s** (p90 34.5 s, maximum 50.4 s), below the 60 s limit ([answer time](../../docs/eval/answer-time.md)). Preliminary on 30/11/2026: commit `13929ef`, 30 v1 questions, median 18.4 s with k = 8 and 22.5 s with k = 10. |

## Git rules (KAN-176)

Checked on 04/12/2026 against the course's Git rules (`weekly-milestones-and-deliverables/README.md`, "Code and Git").

| Rule | Sprint 3 |
|---|---|
| Jira key in every branch name | Every branch has one, except four made by GitHub's web editor, which were not merged |
| Branches merged with `git merge --no-ff` | Branches are merged with `git merge --no-ff` or as GitHub pull requests (merge commits) |
| Jira key in every commit message | 133 of the 190 commits since 18/11/2026 have one. Of the 57 without, 49 were made in GitHub's web editor directly on `main` ("Add files via upload", "Update ..."), so they were also not merged from a branch. The history is not rewritten, because others have built on it |
| Repository structure | As in the course; `rag/` (RAG service) and `web/` (interface) hold the code of the two containers (D2, D6) |

Sprint 4: `main` is protected on GitHub so that changes come only through pull requests whose title and commits carry the Jira key, and edits in the web editor are made on a branch named with the key.

