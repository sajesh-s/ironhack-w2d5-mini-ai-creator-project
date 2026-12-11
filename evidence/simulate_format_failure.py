"""Step 11, case 4: simulate a model that ignores the format (no API calls are made).

Run from the project folder:
    PYTHONPATH=. python evidence/simulate_format_failure.py bad-then-good /tmp/fixed.md   # retry fixes it
    PYTHONPATH=. python evidence/simulate_format_failure.py bad-twice                     # rejected

The real output/podcast_script.md is never overwritten.
"""
import sys
import app, llm_client, output_writer

BAD = "**HOST_A:** Welcome to the show!\nHost B: Thanks.\nNarrator: (music plays)\nHOST_A: World Mechanics raised $30 million."
GOOD = "\n".join(
    f"HOST_{'A' if n % 2 == 0 else 'B'}: Line {n} about World Mechanics and interpretability research today."
    for n in range(10)
) + "\nHOST_A: The article doesn't say who the partners are."

mode = sys.argv[1]
replies = iter([BAD, BAD] if mode == "bad-twice" else [BAD, GOOD])
llm_client.generate_script = lambda messages: next(replies)
# 4a must not overwrite the real artifact: save the corrected script to the scratchpad instead.
if mode == "bad-then-good":
    tmp = sys.argv[2]
    app.save_script = lambda script, article, model: output_writer.save_script(script, article, model, path=__import__("pathlib").Path(tmp))
raise SystemExit(app.run(audio=False))
