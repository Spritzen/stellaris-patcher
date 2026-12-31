---
name: update-check
description: Check the Cold Steel Mix playset and its patch after Stellaris or a playset mod updates. Use when the user says the game or a mod has updated, asks to check patch notes against the patch, or asks for the update check.
---

Follow [docs/update-check.md](../../../docs/update-check.md) step by step. It
holds the commands, how to read the check, how to write the report, and
its gotchas.

Rules from it that are easy to miss:

- Propose fixes in the report and wait for the user before adding any
  ([decision 25](../../../docs/decisions.md)).
- Don't ask whether the game and the launcher are closed before the rebuild's
  `cold-steel-mix --write`. They always are
  ([decision 65](../../../docs/decisions.md)).
- Run with `--notes`, and read "Older mod copies" against the notes, not
  only what changed since the baseline. Most mods lag a release, and an
  older copy undoes a game fix without logging anything.
- Read only findings marked new. Reviewed ones haven't changed since the
  last accept. Accept once the report is written, so they stay skipped.
- Run `make check-install` too: it fails when the update ended or broke a fix.
- Accept the folder of the check you read: `--accept <folder>`. If it's
  refused, something updated since. Run the check again and read what's new,
  rather than accepting the new folder unread.
