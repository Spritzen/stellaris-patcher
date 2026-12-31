---
name: build-patch
description: Build the Cold Steel Mix patch mod and link it into the game, optionally adding it to the playset. Use when the user asks to build, rebuild or write the patch, or after a fix has been added or changed.
---

Follow [Build it](../../../docs/patches/cold-steel-mix.md#build-it) in
docs/patches/cold-steel-mix.md.

- Run `make check-install` beside the dry run. It fails when an update has
  ended or broken a fix. Say so, but still build.
- Run it without `--write` first, and show the user which fixes are written
  and which are left out, with the reasons.
- A `BROKEN` fix failed on something it doesn't expect. The others are still
  written. Tell the user which one and why, and offer to mend it.
- Don't ask whether the game and the launcher are closed. They always are
  when the user asks for a build: run `--write` straight after the dry run
  ([decision 65](../../../docs/decisions.md)).
- `--add-to-playset` writes Cold Steel's files: pass `--cold-steel-closed`
  only after the user says Cold Steel is closed.
- End by reminding the user to **rebuild Cold Steel Mix in Cold Steel**. The
  game only sees the patch once it's rebuilt.
