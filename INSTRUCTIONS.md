# Instructions

Everything you need to do, in order. If something here is unclear, ask me in the
group chat before you guess. Guessing is how we end up with ten incompatible files.

## What we are building

A search engine over 1,398 short aeronautics abstracts (the Cranfield collection).
Type a query, get the 10 best documents. Then we measure how good the results are
using 225 test queries with known correct answers. That is the whole project.
It is worth 15% of the course mark, and the demo is where each of us gets asked
about the code.

## 1. Set up your machine (do this today or tomorrow)

1. Install Python 3.9 or newer, Git, and VS Code (or any editor you like).
2. Check: `python --version` and `git --version`.
3. Tell Git who you are. Use your real name, because commit history is how we
   prove who did what:

        git config --global user.name "Your Real Name"
        git config --global user.email "your@email"

4. Accept the GitHub invitation I sent and clone the repository:

        git clone <repository link>
        cd ubasearch

5. Install the libraries:

        pip install -r requirements.txt

6. Run the starter program:

        python starter.py

   The last line must be `MAP = 0.778`. If it is not, tell me right away
   with the error message. Do not start coding on a broken setup.

7. Download `cran.all.1400`, `cran.qry` and `cranqrel` from the LMS and put them
   in `data/`. Open each one and look at the first lines so you know what the
   data looks like.

8. If you need NLTK stop words: `python -c "import nltk; nltk.download('stopwords')"`
   Do it once, while you have a good connection. Person 1 may decide to use our own list instead.

## 2. Read three things before you write any code

1. `docs/RULES.md` (10 minutes)
2. `docs/CONTRACT.md`. This is the most important file in the repo. It says what
   your functions take in and give out. Your code must match it exactly.
3. The header at the top of your own file, and the matching lecture notes.

## 3. Your work cycle

Do this every time you work.

1. Update your copy:

        git checkout main
        git pull origin main

2. Switch to your branch (first time: create it, name is in the README table):

        git checkout -b m2-postings        # first time only
        git checkout m2-postings           # afterwards
        git merge main                     # bring in the latest work from others

3. Write your code in YOUR file only. Follow the signatures in the contract.
4. Test it on the 3-document sample in `tests/sample_data.py` first. Only then
   on the real data.
5. Run your tests: `python -m pytest tests/test_<your file>.py`
6. Commit small and often, with a message that says what changed:

        git add <your files>
        git commit -m "index: store word positions in postings"

7. Push your branch: `git push origin m2-postings`
8. When a piece works, open a Pull Request on GitHub into `main` and tell me.
   I review and merge. Nobody pushes straight to `main`.
9. Write in your worklog (see below). Do it the same day, not on the last night.

## 4. Your worklog

Your file is in `docs/worklog/`. For each day you work, add an entry:
what you did, what broke, how you fixed it, what you decided and why. Also record
any source you used (website, book, another person, AI tool) and what you took
from it. This is not decoration. It feeds the contribution statement in the
report, and it protects you if anyone questions the originality of your code.
Keep it plain and honest. Short entries are fine, empty worklogs are not.

## 5. What "done" means for a module

- Functions exist with the exact names and signatures in the contract
- Works on the sample and on the real Cranfield data
- Tests written and passing
- Every function has a docstring
- Pull request merged
- Worklog up to date
- You can explain every line of it without looking, and you have read at least
  the headers and main functions of the modules next to yours

## 6. Schedule

Dates are mine and I will adjust them if needed. Today is Sunday 6 December.

| When | What |
|------|------|
| Sun 6 to Mon 7 Dec | Setup done, `starter.py` prints 0.778, rules read. Report back in the group chat. |
| Wed 9 Dec | First working version of your functions pushed, even if rough, so others can plug in. |
| Fri 11 Dec | All modules finished, tests passing, pull requests merged. |
| Sat 12 to Sun 13 Dec | Person 8 runs all experiments and records the baseline. Person 9 tunes Rocchio. |
| Mon 14 Dec | Interface connected to the real search functions. README commands checked on a clean clone. |
| Tue 15 to Wed 16 Dec | Report sections written by their owners. I assemble. |
| Thu 17 Dec | Demo rehearsal. Code freeze that evening, bug fixes only. |
| Fri 18 Dec | Submission. |

The demo is in Week 11 or 12. We will know the exact slot once the lecturer says.

## 7. The demo

Ten minutes: a short intro, live searches (a ranked query, a Boolean query, a
phrase query), the results table, the improvement against the baseline, then
questions. The lecturer can ask any of us about any part of the code, so read
everyone's modules at least once. In week 3 of the schedule we will rehearse with
members explaining each other's code.

## 8. Things that will go wrong, and what to do

- **MAP close to 0.** Nearly always the query numbering. The `.I` numbers in
  `cran.qry` skip values, but `cranqrel` counts queries 1 to 225 in file order.
  Use `qid`, not `id`. See the contract.
- **Queries return nothing.** Queries must go through the same `preprocess` as
  documents, with the same `stem` setting as the index (`index["stem"]`).
- **`ModuleNotFoundError`.** Run commands from the project root, not from inside
  a subfolder. For tests use `python -m pytest tests/`.
- **Merge conflict.** It means someone edited a file that is not theirs, or you
  forgot to merge `main` into your branch. Stop and message me. Do not
  force-push.
- **Waiting on someone else's function.** Do not wait. Write a small fake version
  inside your test file following the contract and keep going.
- **You need a change to the contract.** Message me. Do not change your function
  quietly. I will update `CONTRACT.md` and tell everyone.

## 9. Asking for help

Post in the group chat with: what you ran, what you expected, what happened, and
the full error text. "It doesn't work" costs us a round of questions. Ask early.
If you have been stuck for more than an hour, ask.
