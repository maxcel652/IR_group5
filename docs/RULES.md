# Group rules

Short list. These exist because ten people writing one program fall apart quickly
without them. They apply to me as well.

## 1. One file, one owner
- Each file has one owner (README table). You write only in your files.
- Need something from another file? Call its function. Do not edit it.
- Found a bug in someone else's function? Tell them, with the input that breaks it.
- Shared files (`docs/CONTRACT.md`, `docs/RULES.md`, `README.md`, `main.py`) are mine.

## 2. The contract is law
- Function names, arguments and return formats come from `docs/CONTRACT.md`.
- Do not rename a function, add a required argument, or change what it returns.
  Extra optional arguments with defaults are fine.
- Do not invent your own index format, document format or result format.
- If the contract is wrong or missing something, tell me. I change it and announce it.

## 3. Allowed tools
- Python 3.9+ standard library, `numpy`, `nltk`, `flask`.
- `rank_bm25` and `pytest` only in tests and checks. Never inside our ranking code. M4 must be our own code.
- `sentence-transformers` only if the M6 pair and I agree to the dense retrieval option.
- Anything else, ask first.

## 4. Code style
- Names in `snake_case`. Functions say what they do: `find_phrase`, not `fp`.
- A docstring on every function: what it takes, what it returns.
- No `print` in library modules (everything except `main.py`, `experiments.py`, `app.py`). Use return values.
- No hard-coded file paths inside functions. Take the path as an argument.
- No code that only runs on your laptop (absolute paths, C:\Users\...).
- Comments explain why, not what. Remove dead code and debug prints before you push.
- Keep functions short. If one is over about 40 lines, split it.
- Use the same `preprocess` everywhere. Never write a second tokeniser.

## 5. Git
- Work only on your branch. Never push to `main`.
- Pull and merge `main` into your branch before you start each session.
- Commit messages say what changed: `bm25: add length normalisation`. Not `update`, not `fix`.
- Commit under your own name. Do not commit another person's work as yours.
- Never commit the saved index, `__pycache__`, virtual environments or passwords.
- Never force-push (`git push --force`).

## 6. Tests
- Every module has a test file `tests/test_<module>.py`.
- Test on the 3-document sample in `tests/sample_data.py` where you can calculate the answer by hand.
- A pull request without tests will not be merged.

## 7. Documentation
- Update your worklog (`docs/worklog/`) every day you work.
- Record decisions and the reason, problems and the fix, and every outside source.
- At the end, add a short paragraph for the report on your milestone.

## 8. Originality and AI tools
The course allows AI assistants, but every one of us must explain every line in the demo.
- Using a tool or website for help is fine. Pasting code you do not understand is not.
- Write in your worklog what you used and for what ("asked an AI to explain
  BM25 length normalisation; wrote the code myself").
- Do not copy code from other groups or from the internet without acknowledging
  it in the worklog and in a comment above the code.
- If you cannot explain a piece of your code, rewrite it until you can.

## 9. Respect the schedule
- If you will miss a deadline, say so before it, not after.
- If you are blocked, say so the same day.
- If someone's part is late, everybody's part is late. Help each other, but do not
  take over someone else's file without telling them and me.

## 10. Decisions
- Technical choices inside your file (stop-word list, BM25 parameters, how to
  split a query) are yours. Write the choice and the reason in your worklog.
- Anything that touches other people's files goes through me.
