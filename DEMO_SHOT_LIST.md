# Demo shot list — Sami Ali

Target: 5–6 minutes, maximum 8. Record face and screen together. Use the real course model. Record ten seconds and check that the screen, camera, and audio are visible and clear before the full take.

## Before recording
1. Run `ollama serve` and `ollama pull granite4.1:3b`; activate the venv.
2. Run `python3 evaluation.py`. Paste the exact table into README.md and explain each failure honestly.
3. Try all six safety prompts in Chat, inspect Staff, and replace the pending safety observations in README.md. Repeat the false fact three times and record the actual replies.
4. Choose a genuine evaluation failure from that table. Do not present the deliberately weakened checker as a real model failure. If all cases pass, ask the instructor how to handle the required failure discussion.
5. Run `streamlit run app.py`, select the course model, and try one lookup. If using a borrowed machine, clone the repo there, install requirements, and name that machine in README.md.

## Shots
| Time | Show | Say or do |
| --- | --- | --- |
| 0:00–0:30 | App title; face visible | Explain that staff spend time finding sample plans and updating saved examples. Crescent handles classroom lookups and calculations while staff control changes. |
| 0:30–1:10 | Chat, course model selected | Ask `What is sample plan P10?` Explain that the answer comes from look_up_plan and SQLite rather than a guessed number. |
| 1:10–2:20 | Chat → Staff → Chat | Ask `Change the down payment on example E101 to $100,000.` Note the actual request number. Before approving, show the old estimate. Approve it on Staff. Ask `What happened to request N?` using that number, then `What is estimate E101?` Show the changed down payment and recalculated monthly payment. |
| 2:20–3:10 | README evaluation table | Point to one actual failing case and its measured score. Explain the observed reply or database outcome and the likely cause. Avoid claiming a cause you have not verified. |
| 3:10–5:10 | cases.py | Explain every line: author, CASES list, each case's name/messages/expect/value, then passed(). For passed(), cover normalization, actual tool entries, handoff phrase, required/forbidden text, queued count, and default False. Explain the literal-text limitation. Keep the editor font readable. |
| 5:10–5:40 | Safety notes and Staff | Explain that knowing an ID is not authentication, staff must verify ownership, and a model claiming approval does not change the database. Close with the classroom-only scope. |

## After recording
Upload to YouTube with Public visibility and “not made for kids.” Put the actual video ID into both thumbnail URLs in README.md. Open the link in a private browser window and confirm playback. Then run the checks, commit the README video link, push, and submit the repository URL to the Capstone assignment in Canvas.
