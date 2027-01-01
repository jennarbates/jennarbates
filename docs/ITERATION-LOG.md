# Iteration log

## 2027-01-01: gap in the terminal note

**Problem:** the profile showed a wide hole after "spend millions". The Dec 23 commit 07c0865 edited `terminal/top.svg` by hand, replacing three words with one. Each word has a fixed position, so the words after it did not move.

**Also found:** `tools/terminal_svg.py` and the alt text in `README.md` still had the old wording, so the next run of the script would have undone the Dec 23 change.

**Fix:** changed the wording in the script and ran `python tools/terminal_svg.py`. Only `top.svg`, the alt text and that one line of the script changed.

**Decision:** edit the script, not the SVG. Editing positions in the SVG by hand again was turned down, because it is what caused the gap and the script would overwrite it.

Before:

![Before: a hole after "spend millions"](screenshots/2027-01-01-gap-before.png)

After:

![After: the sentence reads without a hole](screenshots/2027-01-01-gap-after.png)

The screenshots are the SVG rendered with headless Edge. The first attempt, with the old `--headless` flag, exited 0 and wrote no file; `--headless=new` worked.

**Next:** nothing.
