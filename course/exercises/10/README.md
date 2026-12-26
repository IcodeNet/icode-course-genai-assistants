# Prompting, in short: measure two prompts

## Concept

Harbour View Hotel's inbox gets every kind of guest message: bookings, complaints, questions and thanks. The front desk wants each one sorted into one of four **labels** (booking, complaint, question, praise) as it arrives, so that complaints are read first. A small language model can do the sorting, if it is asked well. "Asked well" is not a matter of taste. This lesson recaps, in short, how to ask, and then measures two ways of asking on the same messages, with numbers, so that the choice between them rests on evidence.

This course builds on [Prompt engineering with local models](https://github.com/IcodeNet/icode-course-prompt-engineering), and does not repeat it. The recap below names the ideas this course uses, and links to the lesson that teaches each one in full.

## Theory

**A recap of prompting.** A **prompt** is the text you send to a model. Five ideas from the prompt engineering course matter here:

- **Zero-shot prompts:** an instruction and the input, with no examples. Say exactly what to do and in what form to answer. ([Zero-shot prompts](https://github.com/IcodeNet/icode-course-prompt-engineering/blob/main/course/exercises/02/README.md))
- **Few-shot prompts:** the same instruction with a few worked examples first, which show the model the form of the answer. ([One-shot and few-shot prompts](https://github.com/IcodeNet/icode-course-prompt-engineering/blob/main/course/exercises/03/README.md))
- **Temperature:** how freely the model picks its next word. At 0 it always takes the likeliest word, which suits a task with one right answer. ([How a model picks its next word](https://github.com/IcodeNet/icode-course-prompt-engineering/blob/main/course/exercises/01/README.md))
- **Roles:** a system message sets the model's job for the whole conversation, apart from the user's input. The planned lesson on a chatbot uses it. ([Roles, and generating code](https://github.com/IcodeNet/icode-course-prompt-engineering/blob/main/course/exercises/08/README.md))
- **Measuring:** a prompt is judged by its score on a golden set, never by one good-looking reply. ([Measuring a prompt](https://github.com/IcodeNet/icode-course-prompt-engineering/blob/main/course/exercises/09/README.md))

**The golden set.** A **golden set** is a list of cases whose right answers a person has checked and trusts. `course_support/triage.py` holds the hotel's: 12 invented guest messages, three for each label, each with the label a person gave it. It also holds the two prompts. The zero-shot prompt is the instruction and the message. The few-shot prompt adds four worked examples, one per label, before the message. Those examples are kept out of the golden set on purpose: a prompt that shows the model the very messages it is then scored on measures nothing.

**Read strictly, and refuse to guess.** The prompt asks for the label only. A reply such as "This message is a complaint." contains the right word, and a program that searches for it would also accept "Praise or question" as praise. So `parse_label` accepts a reply only when, after spaces, capital letters and a full stop or exclamation mark at the end are set aside, it is exactly one of the four labels. Anything else is **unreadable**. An unreadable reply is a fault of the prompt as much as a wrong one: the program that reads the label cannot use it.

**Three counts and a share.** `score` counts, for each prompt, the replies that are **right** (the expected label), **wrong** (another label) and unreadable, and the **accuracy**: the share of messages labelled right, from 0 to 1.

**What a prompt costs.** A model reads every word of the prompt on every request, and the time it takes, or on a paid service the price, grows with the prompt's length. Models count text in **tokens**, pieces of words; this lesson counts words, which is a rough stand-in for tokens and good enough to compare two prompts in the same language. The few-shot prompt is longer on every request. It is worth keeping only if it earns that length.

**A rule for choosing.** `choose_prompt` starts from the shortest prompt and switches to the most accurate one only when its accuracy is higher by at least `MIN_GAIN`, 10 percentage points, a choice. With 12 messages, one message is about 8 points, so 10 points means at least two more messages right, not one lucky one. Writing the rule down before you look at the numbers keeps you honest: the decision is the rule's, not your mood's.

**Two ways to run this lesson.** Read this before you run anything:

- **The tests, and `python main.py`, use no model.** They use the course's **stand-in model**, `course_support/stand_in.py`: a function that returns **hand-written** replies, in order. They are not a recording of any model. They are written in the shape that a small model's replies take, with the faults its replies really have (a sentence instead of a label, a wrong label, a hedge between two), so that every count has something to count. The numbers they give show how the measurement works. They are not evidence that one prompt beats the other on a real model.
- **`python main.py --live` uses the real model**, `qwen2.5:0.5b`, through [Ollama](https://ollama.com/), a free program that runs models on your own computer, if you have set it up. It sends each prompt to Ollama's [generate API](https://github.com/ollama/ollama/blob/main/docs/api.md) at temperature 0. Its replies are different from the stand-in's and can differ between computers, so its numbers are yours to read; this lesson quotes none of them.

## Check questions

```question
id: strict-parsing
prompt: The model replies "This message is a complaint." and the right label is complaint. Why does the lesson count it as unreadable, not right?
options:
  - Because the model is wrong
  - Because the prompt asked for the label only, and a reader that searches a sentence for a label would also accept a hedge such as "Praise or question"; refusing to guess keeps the score honest
  - Because a full stop is not allowed
answer: Because the prompt asked for the label only, and a reader that searches a sentence for a label would also accept a hedge such as "Praise or question"; refusing to guess keeps the score honest
explanation: >-
  A loose reader turns the prompt's faults into points. A strict one shows that the prompt does not yet get the form
  of answer it asked for, which is something a better prompt can fix.
```

```question
id: examples-apart
prompt: Why are the few-shot prompt's examples kept out of the golden set?
options:
  - To make the prompt shorter
  - Because a prompt that shows the model the very messages it is scored on measures how well it copies, not how well it sorts new messages
  - Because the golden set must have exactly 12 messages
answer: Because a prompt that shows the model the very messages it is scored on measures how well it copies, not how well it sorts new messages
explanation: >-
  The golden set stands for the messages that will arrive tomorrow, which nobody has shown the model. A test in the
  repository checks that no example is in it.
```

```question
id: stand-in-numbers
prompt: With the stand-in replies, the few-shot prompt scores 92% and the zero-shot prompt 50%. What does that tell you about qwen2.5:0.5b?
options:
  - That few-shot prompts are better for it
  - "Nothing: the stand-in replies are hand-written, so the numbers show how the measurement works; only a live run measures the model"
  - That the model gets 92% of messages right
answer: "Nothing: the stand-in replies are hand-written, so the numbers show how the measurement works; only a live run measures the model"
explanation: >-
  The stand-in makes the tests repeatable and needs no model. To learn which prompt suits a real model, run the same
  measurement with --live, on that model.
```

```question
id: cost-of-length
prompt: In your own words, why is a longer prompt not free, even on your own computer?
answer: The model reads every word of the prompt on every request, so a longer prompt takes longer to answer every time, and on a paid service it costs more every time. It is worth keeping only when it earns that cost with a real gain in accuracy.
explanation: >-
  Here the few-shot prompt adds 44 words to every request. Step 1.2 asks when it pays to fine-tune a model, once,
  so that those words are no longer needed.
```

## Hands-on

`main.py` gives you `ask_ollama`, `run_prompt` and the settings, each named and explained, and imports the golden set, the two prompts and the stand-in replies from `course_support`. Write four functions, and read `test_main.py` first, because the tests are the specification:

- `parse_label(reply)`: the label, or `None`. `reply.strip().lower().rstrip(".!")` sets aside the spaces, the capitals and the full stops and exclamation marks at the end.
- `score(replies, expected)`: the counts and the accuracy, and a `ValueError` when the two lists differ in length.
- `average_words(prompts)`: the average number of words; `len(prompt.split())` counts one prompt's words.
- `choose_prompt(results)`: the rule above. `min(results, key=...)` and `max(results, key=...)` pick a name by a value.

Press **Run tests**, and use **Compare** when you are stuck.

**Then run it with the stand-in.** In a second terminal, from the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/10
python main.py
```

The first line says the replies come from the stand-in model. The zero-shot prompt gets 6 right, 2 wrong and 4 unreadable, an accuracy of 50%, with 35 words per prompt on average. The few-shot prompt gets 11 right, 1 wrong and 0 unreadable, an accuracy of 92%, with 79 words. The gain is far above 10 points, so the rule keeps the few-shot prompt, and the last line says what that costs: 44 more words on every request.

**Then try the real model (optional).** In the `course` folder, run `npm run local-model`. It checks that Ollama is installed and running, starts it if it is not running, and downloads `qwen2.5:0.5b` (398 MB, once). If Ollama is not installed, it shows how to install it and changes nothing. Then, in the playground folder, run `python main.py --live`. If Ollama is not answering, it says so and names the command to run. Read your own numbers: which prompt does the rule keep for this model, and how many replies are unreadable? **Experiment:** the words "Reply with the label only." are the prompts' only rule about form. In `main.py`, write `strict_prompt(message)`, which returns `zero_shot_prompt(message)` with `" Do not write a sentence."` added after `"Reply with the label only."` (import `zero_shot_prompt` from `course_support.triage`). Add `PROMPTS["strict"] = strict_prompt` before `main()` runs, and run `--live` again: does the rule now count fewer unreadable replies? The stand-in has no replies for a third prompt, so this experiment runs with `--live` only.

## Recap and next

You recapped zero-shot and few-shot prompts, read replies strictly, measured two prompts on a golden set with three counts and an accuracy, and chose between them with a rule written down first. The longer prompt costs its length on every request. **Next:** step 1.2 asks when it pays to fine-tune a model instead, and what that costs.
