# ROH social media

Public hosting for approved Republic of Heat Instagram carousel slides. Instagram fetches each slide from here when a post goes out.

Only `posts/<sauce id>/<artifact>/01.jpg` to `04.jpg` is allowed, and each file must be a real 1080 × 1350 JPEG under 2 MB. `check.py` enforces this before every push (`.githooks/pre-push`) and on GitHub for every push (`.github/workflows/check.yml`).

Files are added by `node posts.mjs approve <id>` in the private builder repo. Never add them by hand.
