# Start here: the goal, the ideas and the path

## Concept

A **generative model** is a program that makes new content: it writes a reply, draws a picture or speaks a sentence. A language model, the kind that writes text, has been trained on a great deal of text and continues a piece of text one word at a time. That makes it quick to get something that looks finished, and just as quick to send a guest a reply that is wrong, rude or carries somebody else's details. A business can use generative models only when it can show three things: that the model does the task well enough, measured; that a person decides what goes out; and that people can tell when they are reading or hearing something made by AI.

This course builds that, piece by piece, for an invented hotel. You measure prompts, decide when a prompt is enough and when it pays to fine-tune a model, put a person between every draft and the guest, label AI-made pictures and video, build a chatbot that remembers the conversation and hands over to a member of staff, and run a voice assistant on a laptop. The last lesson evaluates an assistant, with numbers.

**The goal.** By the end of this course, you can choose between a prompt and a fine-tuned model with the cost worked out; generate text, pictures and short video with small models on your own computer; keep a person in charge of every draft that goes out, with a record of who decided what; label what AI made; and build and evaluate a chat and a voice assistant that hands over to a person when it should.

**How it runs.** The examples follow an invented hotel, called Harbour View Hotel, its guests and their messages. Every guest, message and reply is made up, and none describes a real hotel or person. Each lesson runs on your own computer, offline and at no cost. Where a lesson uses a model, the tests and the plain run use hand-written stand-in replies, named as such, so they need no model and give the same numbers for everyone; `python main.py --live` asks a small free model on your own computer instead, if you have set one up.

```text
Module 0      start here: needs, and the part of the course that answers each one
Module 1      writing and tuning: measured prompts, prompt or fine-tune, drafts that a person approves
Module 2      pictures and video, labelled as made by AI
Module 3      assistants: a chatbot with memory and hand-over, a voice assistant, and how to evaluate one
```

Modules 0 and 1 are written. Modules 2 and 3 are planned.

**What you need to know first:** simple Python (functions, lists, dictionaries and loops). The course [Prompt engineering with local models](https://github.com/IcodeNet/icode-course-prompt-engineering) helps and is not required: step 1.1 recaps what this course needs from it.

**New to Icode Workshop?** Watch how it works before you go on: the [short video](https://cdn.jsdelivr.net/gh/IcodeNet/Icode-workshop@bd0797be1fec09676fd2e42664b6fc4026d1062d/docs/video/workshop-how-it-works-90s.mp4) (1 minute 24 seconds) or the [full tour](https://cdn.jsdelivr.net/gh/IcodeNet/Icode-workshop@bd0797be1fec09676fd2e42664b6fc4026d1062d/docs/video/workshop-how-it-works-3min.mp4) (3 minutes 20 seconds). Both show how to read a lesson, run the tests, reset your code and compare it with the solution. They are filmed in another iCode course, so the lessons look different and the buttons are the same. The voice is AI-generated, and [captions](https://github.com/IcodeNet/Icode-workshop/tree/main/docs/video) are available.

## Theory

The course has three parts, and each answers a different kind of need:

- **Prompting and fine-tuning:** getting a model to do one task reliably, such as sorting guest messages. A prompt asks; fine-tuning changes the model.
- **Content generation:** making new text, pictures or video, such as a reply to a guest or a picture for an offer.
- **Assistants:** holding a conversation with a guest, typed or spoken, and knowing when to pass it to a person.

**The main terms.** These come up in every lesson.

| Term | What it means | For Harbour View Hotel |
|---|---|---|
| Prompt | The text you send to a model: the instruction, any examples and the input | "Sort this guest message into one of four labels" |
| Few-shot prompt | A prompt that shows the model a few worked examples before the real input; zero-shot shows none | Four example messages, each with its label |
| Golden set | A list of cases whose right answers a person has checked and trusts, used to measure a model or a prompt | Twelve guest messages, each with the label a person gave it |
| Fine-tuning | Training a model further on your own examples, so that it changes, instead of asking it better | Teaching a model the hotel's house style |
| LoRA | Low-rank adaptation: fine-tuning that trains a small add-on to the model and leaves the model itself unchanged | A small add-on that learns the house style, while the model stays as it is |
| Person in the loop | A person checks and decides before a model's output takes effect; also called human in the loop | The front desk approves, edits or rejects each draft reply |
| Audit log | A record, in order, of who did what and when, kept so that it can be checked later | "Draft 3 edited by the duty manager at 09:04" |
| Hand-over | An assistant passing the conversation to a person, with what has been said so far | The chatbot passes a complaint about a bill to staff |

**Measure, never eyeball.** A reply that reads well can still be wrong. Every lesson judges a model's output with a check that gives a number or a yes and no: how many labels are right, whether a draft carries personal details, how long a reply takes. And every number that a lesson quotes comes from running its code.

**Where this course fits.** An AI engineer builds products on top of models, and has to make them useful, safe and worth what they cost. This course sits on the path to becoming an AI engineer:

| Step on the path | What it adds |
|---|---|
| [Prompt engineering with local models](https://github.com/IcodeNet/icode-course-prompt-engineering) | Asking a language model well, and measuring the answers; this course builds on it |
| [LangChain and LangGraph](https://github.com/IcodeNet/langchain-langgraph-course) | Agents: models that use tools, remember and act |
| [AI Agents and Evals](https://github.com/IcodeNet/icode-course-agents-evals) | Testing an agent with golden sets, judges and traces |
| [Classic ML and text analysis](https://github.com/IcodeNet/icode-course-ml-text) | Small models for numbers, labels, groups and text |
| [Hosting models and synthetic data](https://github.com/IcodeNet/icode-course-models-data) | Invented data that is safe to share, and models that you host yourself |
| **This course** | Text, pictures, video and assistants from generative models, with a person in charge |
| [AI governance: fairness, explainability and compliance](https://github.com/IcodeNet/icode-course-ai-governance) | Testing models for unfair results, and keeping the records that the rules ask for |

None of them is required first. The audit log of step 1.3 and the AI-made labels of the planned lessons on pictures and video are the kind of record that the governance course asks for.

## Check questions

```question
id: which-part-sorting
prompt: Harbour View Hotel wants every guest message sorted into booking, complaint, question or praise. Which part of the course answers that?
options:
  - Prompting and fine-tuning, because the need is for a model that does one task reliably
  - Content generation, because the model writes a word
  - Assistants, because a guest wrote the message
answer: Prompting and fine-tuning, because the need is for a model that does one task reliably
explanation: >-
  Sorting has one right answer per message, and the need is to get it right every time. Step 1.1 measures two
  prompts on this task, and step 1.2 asks when fine-tuning would pay instead.
```

```question
id: why-a-person
prompt: A model drafts replies to guests. Why does the course put a person between the draft and the guest?
options:
  - Because a model cannot write a reply
  - Because a draft can be wrong, unkind or carry another guest's details, and a person who decides, with a record, catches what checks miss and answers for what goes out
  - Because the law forbids models from writing text
answer: Because a draft can be wrong, unkind or carry another guest's details, and a person who decides, with a record, catches what checks miss and answers for what goes out
explanation: >-
  Checks in code catch patterns, such as an email address that is not the guest's own. A person catches meaning,
  such as a refund that only the manager may offer. Step 1.3 builds both, and the audit log that records each decision.
```

```question
id: golden-set
prompt: What is a golden set?
options:
  - The examples shown inside a few-shot prompt
  - A list of cases whose right answers a person has checked and trusts, used to measure a model or a prompt
  - The replies that a model gets right
answer: A list of cases whose right answers a person has checked and trusts, used to measure a model or a prompt
explanation: >-
  Without trusted answers there is nothing to measure against. The examples in a prompt must be kept apart from the
  golden set: a prompt that shows the model the very cases it is scored on measures nothing.
```

```question
id: prompt-or-fine-tune
prompt: In your own words, what is the difference between a prompt and fine-tuning?
answer: A prompt asks an unchanged model to do the task, and costs its length on every request. Fine-tuning trains the model further on your own examples, so that it changes; it costs examples and training once, and can make the prompt shorter after that.
explanation: >-
  Both aim at the same thing, a model that does the task well. Step 1.2 works out when the one-off cost of
  fine-tuning beats the cost that a long prompt adds to every request.
```

## Hands-on

Your first job is to match needs to the part of the course that answers them. `main.py` holds `KINDS`, which names each part by what a need asks for, and `NEEDS`, which lists six needs that the hotel has, each with what it asks for. Write two functions, and read `test_main.py` first, because the tests are the specification:

- `kind_for(asks_for)` returns the part of the course for a need that asks for `asks_for`: `kind_for("new text, pictures or video")` is `"content generation"`. Anything that is not in `KINDS` raises a `ValueError`.
- `plan(needs)` groups the needs by part, in the order given, with every part present even when no need asks for it.

Press **Run tests**. A starter fails with "Not implemented" until you write the function, so red at the start is normal. **Compare** shows your code beside the solution when you are stuck.

**Then run it.** Leave the terminal that runs `npm start` open. Open a second one, go to the `course` folder in it, and run:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/00
python main.py
```

On Windows, activate with `.venv\Scripts\activate`. Each part gets two needs. **Experiment:** add the need `"A short video tour of the rooms, with a spoken commentary"` to `NEEDS`, asking for `"new text, pictures or video"`, and run it again. It is content generation, and the planned lesson on video builds it.

## Recap and next

You know the goal of the course, the main terms and where it sits on the path, and you can tell which part of the course answers a need. **Next:** the Module 0 recap, then step 1.1, which recaps prompting in short and measures two prompts on a golden set of guest messages.
