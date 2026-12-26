# Start here: Task 2, N-Gram Text Generator and Evaluation

This is all you need for your certificate. `README.md` describes the full project. It is optional, for those who want to do more.

## Steps

1. **Learn the idea.** An n-gram model writes text by looking at the last words and choosing a word that often comes next. Open data/announcements_train.txt and read 20 lines.
2. **Load the lines.** In Google Colab, load the file. Split each line into words. How many lines and how many different words are there?
3. **Count word pairs.** For each word, count which words follow it. Show the three most common next words for two words you choose.
4. **Write new lines.** Start with a first word and pick the next word again and again. Make 10 new announcements.
5. **Judge them.** Mark each of the 10 lines "makes sense", "almost" or "nonsense". Is one of them copied word for word from the file?
6. **Write what you learned.** In 5 to 8 sentences: what does this simple model do well, and why can it not know if a boat really leaves at that time?

## What you submit

- A link to your Colab notebook, with the 10 lines visible

Write this title at the top of your work: **Task 2: N-Gram Text Generator and Evaluation**

Paste one link that opens without signing in into Task 2 on your Torodo dashboard. More links go into the note for your reviewer.

## What your reviewer looks for

- The word pairs are counted from the file.
- 10 lines are written by your model and judged by you.
- Your text explains why the lines can be wrong.


## Run the interactive dashboard against the real Python model

From the project root, run `python server.py`, then open `http://127.0.0.1:8000` in Chrome. Do not double-click the HTML file: the browser needs the local Python API. Stop the server with Ctrl+C.

## Finish the human evaluation

Follow `HUMAN_EVALUATION_GUIDE.md`. This is the only part that requires real people. Do not invent ratings.
