# Pilot protocol (KAN-205)

The pilot measures whether users find the relevant AI Act provisions faster with the assistant than with a manual search of the official text (O1). It runs in person on the pilot computer between 16/12 and 23/12/2026. The results go to `docs/eval/pilot.md`.

## Participants

Five technical professionals act as EdTech developers. They are recorded only as P1 to P5. No names or other personal data are stored with the results.

## Conditions

- Manual: the participant searches the [consolidated text of 27/07/2026 on EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02024R1689-20260727) in a browser. The browser's find function is allowed. Other websites, search engines and AI tools are not.
- Assistant: the participant uses ELIZA in the browser and may open the source texts it shows. The participant may copy the question or ask it in their own words, in English.

## Tasks

| Task | Set | Use case | Question ID | Need | Question shown to the participant | Accepted provision |
|---|---|---|---|---|---|---|
| T1 | 1 | (a) admission | A-08 (v2) | whether the rules concern the product | We're building a system that a city education office will use to assign children to primary schools, based on their home address and whether a sibling already attends the school. It doesn't accept or reject anyone; it only decides which school each child goes to. Is that the kind of system the AI Act lists with admission tools? | Annex III, point 3(a) |
| T2 | 1 | (b) learning-outcome assessment | B-06 (v1) | from when the rules apply | We plan to launch an AI tool that marks students' essays and gives each one a score. From what date do the AI Act's high-risk rules apply to a tool like this? | Article 113, point (c) or (c)(i) |
| T3 | 2 | (c) level placement | C-08 (v2) | what must be done | Every term we retrain our placement model on how students did in the level it gave them, so its own placements become part of its next training data. Does the AI Act say anything about this? | Article 15(4), or Article 10(2), point (f) |
| T4 | 2 | (d) exam monitoring | D-07 (v1) | a condition or exception | Our proctoring tool only creates a list of moments when a student left the camera view, and a human proctor makes every decision. Could this be outside the high-risk rules? | Article 6(3) |

The accepted provisions come from the gold sources of the questions. They are fixed here before the pilot and are not shown to participants. T3 accepts either provision, because both deal with a system's outputs returning as its training data.

### How the tasks were chosen

The tasks come from the `val` split of `docs/eval/eval-set-v2.csv`, one per use case. They were chosen with these rules:

1. The question is a scenario question, is not a follow-up and names no article or annex.
2. A developer or technical lead asks it about their own product.
3. One provision answers the question directly, or the accepted alternatives are written down, so that success can be checked.
4. The four tasks have different accepted provisions, so that one task does not give away the next.
5. Each task covers a different need: whether the rules concern the product, from when they apply, what must be done, and a condition or exception.
6. Each set has one question kept from v1 and one question added in v2.

The assistant's earlier answers were not used in the choice.

The `val` questions were used during development. The pilot therefore measures the users' search time. It does not measure the model's performance on unseen questions.

## Order

Each participant does all four tasks, two in each condition, and sees each question once. Within a set, the lower task number comes first.

| Participant | First | Second |
|---|---|---|
| P1 | Set 1, manual | Set 2, assistant |
| P2 | Set 1, assistant | Set 2, manual |
| P3 | Set 2, manual | Set 1, assistant |
| P4 | Set 2, assistant | Set 1, manual |
| P5 | Set 1, manual | Set 2, assistant |

Three participants start with the manual search and two with the assistant. Each condition has 10 task results in total.

## Session steps

1. Explain the two conditions and ask the participant not to enter personal information.
2. Do one untimed practice question in each condition: "Our AI tutor chatbot talks directly to students. Which transparency rules apply?"
3. Show the first task and start the timer when the question is visible.
4. The participant writes down the provision that answers the question, and at most three provisions. Stop the timer when the participant says the answer is final.
5. Repeat for the other tasks in the order above. Before each task with the assistant, press "New session".
6. Ask the participant to fill in the [post-task survey](pilot-survey.md) right after the last task.

The facilitator does not help with the tasks and does not say whether an answer is correct. The time limit is 10 minutes per task.

## Task success

A task is successful when the participant names an accepted provision from the task table within the time limit, at the level of detail given there. For example, "Annex III" alone is not enough for T1. Other provisions in the answer do not change the result.

A task that reaches the time limit is recorded as 600 seconds and not successful.

## Task log

| Participant | Task | Condition | Time (s) | Provisions named | Success (yes/no) | Opened or searched for another provision before answering (assistant only, yes/no) | Problem seen |
|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  |

Problems seen during the pilot are logged under KAN-209.

## Measures

- Median time per condition, over all tasks, including the unsuccessful ones.
- Task success rate per condition: successful tasks / tasks done.

O1 is met when the median time with the assistant is at least 20% shorter than with the manual search, and an accepted provision is found in at least as many tasks as with the manual search.

## System version

The commit of the tested system is recorded in `docs/eval/pilot.md` before the first session. The same commit is used for all participants.
