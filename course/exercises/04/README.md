# Recap: what we learned

Module 0 starts from what Harbour View Hotel wants from generative AI and sorts each need by the part of the course that answers it: one task done reliably with a prompt or a fine-tuned model, new content such as text, pictures or video, or a conversation with an assistant. Writing down which kind of answer a need has comes before choosing any model.

There is no hands-on in this step. `notes.md` is yours to fill in.

## What each step solved

| Step | The problem | What you built | What changes in production |
|---|---|---|---|
| 0.1 Start here | Not every need is for the same kind of answer | A check of which part of the course answers each need | Start every project by writing down whether it needs one task done reliably, new content, or a conversation |

## Check questions

```question
id: which-part-poster
prompt: The hotel wants a poster for its spring menu, with a picture made for it. Which part of the course answers that?
options:
  - Content generation, because the need is for new pictures and text
  - Prompting and fine-tuning, because the need is for one task done reliably
  - Assistants, because the need is for a conversation
answer: Content generation, because the need is for new pictures and text
explanation: >-
  The need is for new content, not for a label or a conversation. Step 0.1 sorts each need this way before any
  model is chosen.
```

```question
id: person-in-charge
prompt: Why does the course keep a person in charge of every draft that a model writes for a guest?
options:
  - A fluent draft can still be wrong, leak details or promise what nobody may, and a person answers for what is sent
  - Models cannot write fluent text
  - It makes the drafts faster
answer: A fluent draft can still be wrong, leak details or promise what nobody may, and a person answers for what is sent
explanation: >-
  Step 1.3 builds the approval and the audit log that records each decision.
```

```question
id: measure-a-prompt
prompt: In your own words, why does the course judge a prompt by its score on a golden set and not by one good reply?
answer: One good reply can be luck. A golden set is a fixed list of inputs with their right answers, so two prompts are compared on the same cases, with a number, and the comparison can be run again after every change.
explanation: >-
  Step 1.1 measures two prompts this way, and keeps the shorter one unless the longer one is clearly more accurate.
```

## Further reading

- [Prompt engineering with local models](https://github.com/IcodeNet/icode-course-prompt-engineering): the course that step 1.1 recaps, in full.
- [Ollama's API](https://github.com/ollama/ollama/blob/main/docs/api.md): every setting that the course's `--live` runs send to a local model.

**Next:** step 1.1 recaps prompting in short, then measures two prompts on a golden set of guest messages.
