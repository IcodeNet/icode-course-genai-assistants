# Prompt or fine-tune?

## Concept

In lesson 1 the few-shot prompt sorted the hand-written replies better than the zero-shot one, and cost 44 more words on every request. Harbour View Hotel's team now asks a bigger question: instead of sending worked examples, or a long style guide, with every request, why not teach the model once? That is **fine-tuning**: training a model further on your own examples, so that the model itself changes. A fine-tuned model can do the task with a short prompt, because the examples are now inside it.

Fine-tuning has its own costs: examples that a person has written or checked, training time, a new model to keep and test, and training again when the task changes. So the real question is a decision with numbers: when is a prompt enough, and when does fine-tuning pay? This lesson answers it in three parts. It counts what **LoRA**, the cheapest common way to fine-tune, actually trains; it watches LoRA learn, on a small invented layer, on your computer's main processor in under a second; and it works out when fine-tuning pays back, for five invented needs of the hotel.

## Theory

**What a model is made of.** A language model is mostly **layers**, and each layer is a table of numbers called a **weight matrix**. A layer takes a list of numbers in and gives a list out, by multiplying by its matrix. A layer with 1,024 numbers in and 1,024 out has a matrix of 1,024 × 1,024, which is 1,048,576 numbers. A model's **parameters** are all those numbers; a small model has hundreds of millions of them. **Full fine-tuning** changes every one, which needs memory for each number and for its training state, and leaves you with a whole new copy of the model.

**LoRA, low-rank adaptation.** LoRA ([Hu and others, 2021](https://arxiv.org/abs/2106.09685)) leaves the layer's matrix frozen and trains a small **add-on** beside it: two thin matrices, A and B. A turns the layer's input into a few numbers, and B turns those back into a full output, which is added to the frozen layer's output. How few numbers sit in the middle is the add-on's **rank**. With `d_in` inputs, `d_out` outputs and rank `r`, the add-on trains `r × (d_in + d_out)` numbers instead of `d_in × d_out`. The add-on's output is scaled by `alpha / r`, where `alpha` is a setting that keeps the add-on's effect the same size when the rank changes. B starts at zero, so the add-on changes nothing until training moves it. The paper reports that, for one very large model, LoRA trained about 10,000 times fewer numbers than full fine-tuning and needed about a third of the graphics memory.

**Why a small rank can be enough.** LoRA rests on an assumption: the change that a new task needs from a layer is simple, so a low-rank change, one that passes through a few numbers, captures it. The demonstration in `main.py` tests that on an invented layer of 32 × 32 numbers, with a task whose change has rank 2 (`TASK_RANK`). It trains add-ons of rank 1, 2 and 4 by **gradient descent**: it measures the **error** (the average squared difference between the outputs it gives and the outputs the task wants), works out which way each number of A and B should move to lower it, moves them a small step, and repeats. Everything is invented with a fixed **seed** (`DEMO_SEED`), the starting number of the random-number generator, so you see the same result as everyone else.

**When fine-tuning pays.** A prompt costs its length on every request. Fine-tuning costs training once, and saves the extra prompt words on every request after that. To compare the two in one unit, the lesson counts words. Training reads every example `EPOCHS` times (3, a choice; an **epoch** is one pass through the examples), and a word in training costs about three times a word that the model only reads (`TRAINING_COST_FACTOR`), because training runs the model forwards and then backwards: about 6 operations per parameter for each token, against 2 for reading one ([Kaplan and others, 2020](https://arxiv.org/abs/2001.08361)). So:

```text
break-even requests = examples × words per example × EPOCHS × TRAINING_COST_FACTOR ÷ extra prompt words saved per request
```

Below that many requests, the prompt is cheaper. This counts compute only. It leaves out the people's time to write and check the examples, keeping a second model, and training again when the task changes; all of those make fine-tuning dearer, so treat the break-even as the earliest it could pay, not a promise. It also counts each training example as the message and its answer only, without the instruction that the fine-tuned model still gets at request time; a real training example usually carries that instruction too, which makes training dearer again. For lesson 1, counting each example as the whole zero-shot prompt (about 35 words, the message included) plus its label moves the break-even from 529 requests to 1,470.

**The decision.** `choose_approach` applies five rules, in order, and gives its reason:

1. **The facts change** (this week's prices, today's menu): put the facts in the prompt at request time. A fine-tuned model learns facts as they were on the day of training, and keeps giving the old ones.
2. **A prompt already meets the target**, measured on a golden set as in lesson 1: keep it. Fine-tuning would add cost for nothing.
3. **Too few labelled examples**: fewer than `MIN_EXAMPLES` (200, a choice of this course, not a provider's rule) rarely teach a model more than a good prompt does. Keep the prompt and collect examples.
4. **It would not pay back** within the requests expected: keep the prompt.
5. **Otherwise, fine-tune.**

**A real LoRA run (optional, not part of the course's tests).** The demonstration shows the idea on one invented layer; it does not fine-tune a language model. To fine-tune a real one with LoRA, the usual tools are Hugging Face's [PEFT library](https://github.com/huggingface/peft) with Transformers and PyTorch. This course does not run that path, and quotes no result from it. It needs those libraries (PyTorch alone is a large download), the base model's files (a model of 0.5 billion parameters, stored at 2 bytes a number, is about 1 GB), a few hundred labelled examples, and time. On a laptop with no graphics card, training even a small model is slow, so a computer with a graphics card, or a hosted notebook that provides one, is the realistic choice. Measure the fine-tuned model on the same golden set as the prompt, with the same strict reading, before you decide.

## Check questions

```question
id: lora-count
prompt: A layer has 1,024 inputs and 1,024 outputs. How many numbers does a LoRA add-on of rank 8 train?
options:
  - 1,048,576, the whole layer
  - 16,384, which is 8 × (1,024 + 1,024), about 1.6% of the layer
  - 8
answer: 16,384, which is 8 × (1,024 + 1,024), about 1.6% of the layer
explanation: >-
  A has 8 rows of 1,024 and B has 1,024 rows of 8. The frozen layer's 1,048,576 numbers stay as they are, so the
  add-on is all that needs training and storing.
```

```question
id: rank-too-small
prompt: In the demonstration, the task needs a change of rank 2. The rank 1 add-on leaves 36.9% of the starting error, and the rank 2 add-on leaves 0.0%. What does that show?
options:
  - That rank 1 needs more training steps
  - That an add-on whose rank is below the rank of the change cannot capture it, however long it trains, and one of the right rank can
  - That a bigger rank is always better
answer: That an add-on whose rank is below the rank of the change cannot capture it, however long it trains, and one of the right rank can
explanation: >-
  Rank 4 also reaches 0.0%, with twice the numbers of rank 2, so a rank above what the task needs adds cost and no
  gain here. On a real model the task's rank is unknown, which is why small ranks are tried first and measured.
```

```question
id: facts-change
prompt: The spa's prices change every week. Why does the rule say to put them in the prompt instead of fine-tuning?
options:
  - Because prices are too long for a model
  - Because a fine-tuned model learns the prices of the day it was trained, and keeps giving them after they change
  - Because fine-tuning cannot learn numbers
answer: Because a fine-tuned model learns the prices of the day it was trained, and keeps giving them after they change
explanation: >-
  Fine-tuning suits a skill or a style that stays the same. Facts that change belong in the prompt, looked up at the
  moment of the request.
```

```question
id: break-even
prompt: In your own words, why is the break-even number the earliest that fine-tuning could pay, not a promise?
answer: It counts only the compute of training against the prompt words saved. It leaves out the people's time to write and check the examples, keeping and testing a second model, and training again when the task changes, which all add to the cost of fine-tuning.
explanation: >-
  For the house style with 500 approved replies, fine-tuning pays back after 900 requests by compute alone. The
  other costs move that point later, and a decision should name them.
```

## Hands-on

`main.py` gives you the demonstration (`demo_task`, `error`, `fit_adapter`), the five invented needs (`hotel_needs`) and the settings, each named and explained. Write four functions, and read `test_main.py` first, because the tests are the specification:

- `lora_parameters(d_in, d_out, rank)`: how many numbers the add-on trains, and a `ValueError` for a rank below 1.
- `adapter_output(x, weight, a, b, alpha)`: the frozen layer's output plus the scaled add-on's. In numpy, `@` multiplies matrices and `.T` turns one on its side (its **transpose**), so `x @ weight.T` is the frozen layer's output for every row of `x`.
- `break_even_requests(extra_prompt_words, examples, words_per_example)`: the formula above, rounded up with `math.ceil`, and `None` when nothing is saved.
- `choose_approach(need)`: the five rules, with the reasons in the docstring.

`fit_adapter` calls your `adapter_output`, so the demonstration works once it does. Press **Run tests**, and use **Compare** when you are stuck.

**Then run it.** In a second terminal, from the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/02
python main.py
```

It needs no model. First the counts: for the 1,024 × 1,024 layer, rank 4 trains 8,192 numbers (0.78% of the layer), rank 8 trains 16,384 (1.56%) and rank 16 trains 32,768 (3.12%). Then the demonstration: rank 1 trains 64 of the invented layer's 1,024 numbers and leaves 36.9% of the starting error; rank 2 trains 128 and leaves 0.0%; rank 4 trains 256 and leaves 0.0%. Then lesson 1's numbers: its few-shot prompt adds 44 words to every request, and fine-tuning on 200 examples of 13 words would pay that back after 529 requests. Last, the five needs: sorting messages keeps the prompt, because it meets its target; the spa's prices go in the prompt; the house style starting now keeps the prompt and collects examples; describing 40 rooms once would not pay back; and the house style with 500 approved replies is fine-tuned, paying back after 900 of 10,950 requests. Every need and its numbers are invented, and the house-style needs assume a 400-word style guide, as `hotel_needs` says.

**Experiment:** set `TASK_RANK` to 4 and run it again. Which add-ons can now learn the task? Then set it back, and in `hotel_needs` change the last need's `"requests"` to 500: the rule now keeps the prompt.

## Recap and next

You counted what LoRA trains, watched an add-on of the right rank learn a task that a smaller one could not, and decided between a prompt and fine-tuning with a rule and a break-even worked out in one unit. **Next:** lesson 3 has a model draft replies to guests, and puts a person between every draft and the guest.
