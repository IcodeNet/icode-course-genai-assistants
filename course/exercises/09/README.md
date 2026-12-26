# Recap: what we learned

Module 1 started from a hotel that wants a small model to sort its guests' messages and draft its replies, and asked three questions in turn: which prompt, measured; whether to change the model itself; and how to make sure nothing reaches a guest without a person's decision. One idea sits under all three lessons. A model's output is worth only what its checks and measurements prove, and the thresholds of those checks (the gain that pays for a longer prompt, the fewest examples worth fine-tuning on, the word limits and blunt phrases of a reply) are decisions that a person makes and writes down. The stand-in replies made every measurement repeatable; they measured the measurement, and only a live run measures a model.

## What each step solved

| Lesson | The problem | What you built | What changes in production |
|---|---|---|---|
| Start here | Not every need is for the same kind of answer | A check of which part of the course answers each need | Start every project by writing down whether it needs one task done reliably, new content, or a conversation |
| 1. Prompting, in short | Two prompts look equally good, and one costs more on every request | A strict label reader, three counts and an accuracy on a golden set, and a choosing rule written down first | A golden set of hundreds of real cases, labelled by people, kept apart from any example, and measured again whenever the model or the prompt changes |
| 2. Prompt or fine-tune? | Fine-tuning sounds better and has costs that a prompt does not | LoRA's count, a LoRA add-on learning on the CPU, a break-even in requests and a five-rule decision | Fine-tune with PEFT on a computer with a graphics card, measure the tuned model on the same golden set, and count the people's time and the second model's upkeep |
| 3. Business drafts with a person approving | A fluent draft can leak, offend or promise what nobody may | Data minimisation, checks before sending, approve / edit / reject with a gate that holds for people, and a hash-chained audit log | Real names and roles from the staff's sign-in, the log kept where its subjects cannot edit it, and the checks tuned on real drafts that people rejected |

## Check questions

```question
id: measured-or-stand-in
prompt: Which of these numbers is evidence about qwen2.5:0.5b?
options:
  - The 92% that the few-shot prompt scores on the stand-in replies in lesson 1
  - The accuracy that python main.py --live prints for lesson 1 on your own computer
  - The 900 requests after which fine-tuning pays back in lesson 2
answer: The accuracy that python main.py --live prints for lesson 1 on your own computer
explanation: >-
  The stand-in replies are hand-written, so their scores show how the measurement works. The break-even is
  arithmetic on invented assumptions. Only a live run puts the real model through the measurement.
```

```question
id: same-unit
prompt: Lesson 2 compares a longer prompt with fine-tuning by counting words for both. Why convert training into words of reading?
options:
  - Because training reads no words
  - So that a one-off cost and a cost on every request are in one unit, and the break-even can be worked out; a training word counts about three times a word that is only read
  - Because words are cheaper than tokens
answer: So that a one-off cost and a cost on every request are in one unit, and the break-even can be worked out; a training word counts about three times a word that is only read
explanation: >-
  Two costs in different units cannot be compared. With the training cost in words read, the break-even is the
  training cost divided by the words saved on each request.
```

```question
id: decisions-in-code
prompt: In your own words, which choices in Module 1 were made by people rather than worked out by a program, and why are they named constants in the code?
answer: The 10-point gain that pays for a longer prompt, the 200 examples worth fine-tuning on, the 3 epochs, the word limits of a reply, the blunt phrases, the 3 capital letters that read as shouting, and the scripted reviewer's decisions. They change the result, so they are named and commented in one place where a reviewer can find, question and change them.
explanation: >-
  A program counts and compares; the thresholds around it are decisions. Lesson 3 goes further: the decision on
  each draft belongs to a named person, and the audit log records it.
```

## Further reading

- [Prompt engineering with local models](https://github.com/IcodeNet/icode-course-prompt-engineering): the course that lesson 1 recaps, in full.
- [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685): the paper behind lesson 2's add-on.
- [Hugging Face PEFT](https://github.com/huggingface/peft): the library that fine-tunes real models with LoRA.
- [Python's hashlib](https://docs.python.org/3/library/hashlib.html): the SHA-256 fingerprints of lesson 3's audit log.
- [Ollama's API](https://github.com/ollama/ollama/blob/main/docs/api.md): every setting that the lessons' `--live` runs send to a local model.
