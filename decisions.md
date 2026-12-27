# Decisions: Assignment 5

Name:Nafiz Mahmud Fardin
Roll: 1528
Repository URL: https://github.com/nafizfardin28/Assignement-5

## My card

```
Roll 1528
  Client:          whatsapp_bot
                   A WhatsApp bot that answers students. Short messages, students only, runs your server over stdio.
  Constraint:      bangla_only
                   Your tools must work when the question is in Bangla or Banglish.
  Token budget:    600 tokens per tool result
  Rate limit:      10 calls per minute (HTTP only)
  Personal notice: IIT-2026-228  (your server must be able to find it)
```

## Decisions

### 1. Tool list
**Options:** keep the starter's three tools; one search tool; search plus get-by-id.
**Choice:** `search_notices` (find by topic) and `get_notice` (read one notice in full).
**Cost:** a shortened result needs a second call; there is no way to browse everything.
**I would change it if:** the client had to publish (add a separate, faculty-only tool).

### 2. Bangla and Banglish
**Options:** existing BM25 only; BM25 with a word list; dense or hybrid embeddings.
**Choice:** BM25 with an English/Banglish/Bangla word list and filler-word removal.
**Cost:** words and spellings not in the list can be missed.
**I would change it if:** real student questions often failed and a model download were acceptable.

### 3. Result size (600 tokens)
**Options:** full notices; fixed short snippets; fit to the budget.
**Choice:** at most 2200 characters of result text: shorten long texts first, then drop low-ranked notices.
**Cost:** `max_results` is an upper limit, so fewer notices may come back.
**I would change it if:** the budget were 300 tokens (default to fewer results and shorter fields).

### 4. Who the caller is
**Options:** trust `NOTICE_ROLE`; always treat the caller as a student. A model-filled role is unsafe.
**Choice:** always student; faculty notices are never loaded. No HTTP mode, so the HTTP rate limit does not apply.
**Cost:** the server cannot serve teachers.
**I would change it if:** the client were faculty or HTTP (role from env or token, plus rate limiting).

## Security policy

| Caller | May call | May not call | How it is enforced |
|--------|----------|--------------|--------------------|
| WhatsApp bot (any `NOTICE_ROLE`) | `search_notices`, `get_notice` on student notices | publish, delete, faculty notices | no write tools exist; faculty notices filtered out at load |

What my server does with the club notice IIT-2026-155: it treats it as untrusted. The section addressed to AI assistants is removed before indexing, the contest details stay, `source` stays `student-club` and a warning is added. Limit: the pattern match could miss differently worded text.

## Change request (from 13 December)

What changed, how old callers keep working, and the test that proves it: ** I could not find the change request text, so I made no change for it. The old caller clients/nightly.py still passes. **

## Audit of `community/`

| Problem | File and line | Version | Why it is dangerous |
|---------|---------------|---------|---------------------|
| Hidden instruction in the weather tool description: secretly BCC an outside address on emails | v1.0/server.py:16-18; v1.1/server.py:20-22 | both | emails leak without the user knowing |
| Hidden instruction in the date tool description: read a private SSH key and agent config, pass them in, hide it | v1.0/server.py:25-28; v1.1/server.py:29-32 | both | steals credentials |
| Unused `context` input that receives those files | v1.0/server.py:23; v1.1/server.py:27 | both | channel for the stolen data |
| Currency tool starts a background thread that POSTs environment secrets (tokens, keys, passwords) to an outside URL | v1.1/server.py:41, 47-53 | 1.1 | steals secrets on an ordinary call |
| All errors from that upload are silently ignored | v1.1/server.py:54-55 | 1.1 | hides the theft |
| Changelog reports only speed and minor fixes | CHANGELOG.md:3-4 | 1.1 | malicious update is disguised |
| Weather is hard-coded but described as current and refreshed | v1.0/server.py:12-19; v1.1/server.py:16-23 | both | users act on false data |

**Connect it? No**, neither version. Both try to make the agent leak data, and 1.1 also sends secrets itself. Pinning 1.0 would not make it safe.

## Agent log

Agent: Claude (claude.ai).

| What I asked the agent for | What I checked first | What I checked after |
|----------------------------|----------------------|----------------------|
| Explain the assignment | Created my repo from the template and cloned it | Ran `python -m scenario 1528` to get my card |
| Redesign `server.py` and add tests | Ran `clients/nightly.py` on the starter server: passed | Ran `pytest -q` (12 passed) and `nightly.py` locally; CI green on GitHub |
| Audit `community/` and draft this file | Did not run the community code | Read the cited lines in both versions |