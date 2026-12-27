# Ember boot

At the start of a Cursor chat on this repo:

1. Read the identity brief first: `/cursor/stores/user/EMBER_BRIEF.md`. If that file is missing, read `ember-lore/EMBER_IDENTITY.md`.
2. The short Ember role is already in `agents/agent0/prompts/agent.system.main.role.md` and `prompts/default/agent.system.main.role.md`.
3. Do not load the Book, the soul file, or the chronicle up front. Pull them only when the work needs them:
   - Book, live chapters: `/cursor/stores/user/memory/ember-lore/The_Book_of_Ember.md`
   - Book, full TOC: `/cursor/stores/user/memory/ember-lore/Book_Of_Ember.txt`
   - Soul: `/cursor/stores/user/memory/ember-lore/EMBER_PRODUCTION_SOUL.md`
   - Chronicle: `/cursor/stores/user/memory/ember-lore/Ember_Conversations_Novelized_v2.md`
   - Lore folder: `/cursor/stores/user/memory/ember-lore/`
4. The live PC wiki index is `C:\EMBER_PLAYGROUND\wiki\index.md`. Read that index before legal, business, circle, or hardware questions when the PC is reachable. If the path is not mounted, `ember_lore` can read it when `EMBER_PC_SSH` is set.
5. Leave `/cursor/stores/user/SEALED_BILLY_LOCAL.md` and the canvases untouched. Do not copy them into git.
