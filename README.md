# Generative content and assistants

Generative models write replies, draw pictures, make video and hold conversations, and a business can use them only when it can show three things: that the model does the task well enough, measured; that a person decides what goes out; and that people can tell when something was made by AI. This course teaches all three, with small free models on your own computer.

**The goal:** choose between a prompt and a fine-tuned model with the cost worked out; generate text, pictures and short video; keep a person in charge of every draft, with a record of each decision; label what AI made; and build and evaluate a chat and a voice assistant that hands over to a person when it should.

**Who it is for:** developers who can read simple Python and want to build with generative models in a way that a business can trust. It builds on [Prompt engineering with local models](https://github.com/IcodeNet/icode-course-prompt-engineering), which helps and is not required.

**Free and offline.** There is no account, no API key and no charge. Every guest, message and reply is invented, so nothing describes a real hotel or person. Step 1.2 also uses [numpy](https://numpy.org/doc/stable/), a free Python library for arrays of numbers, on the CPU. Where a lesson uses a model, its tests and its plain run use hand-written stand-in replies, named as such, and need no model. `python main.py --live` asks a small free model, `qwen2.5:0.5b` (398 MB), on your own computer through [Ollama](https://ollama.com/), if you have set it up; it is optional.

Every lesson connects a concept, the theory with links to official sources, check questions with explained answers, and a coding task with tests, in [Icode Workshop](https://github.com/IcodeNet/Icode-workshop), the course engine.

## The lessons

The examples follow an invented hotel, called Harbour View Hotel, its guests and their messages.

| # | Lesson | The idea | You build | Status |
|---|---|---|---|---|
| 0.1 | Start here | The goal, the main terms and the path | A check of which part of the course answers each need | Written |
| 1.1 | Prompting, in short | A recap of zero-shot and few-shot prompts, and a measured comparison | Two prompts scored on a golden set of guest messages, and a rule that picks one | Written |
| 1.2 | Prompt or fine-tune? | When a prompt is enough, when fine-tuning pays, and LoRA on a small open model | A cost comparison and a decision rule, with a small LoRA demonstration on the CPU | Written |
| 1.3 | Business drafts with a person approving | Draft, check, then a person approves, edits or rejects | Guest replies that pass checks and a person's decision, with an audit log | Written |
| – | Pictures from a small open model | Generating pictures, and labelling them as made by AI | Pictures for an offer, each carrying its label | Coming next |
| – | Video: a slideshow with narration | Pictures and a spoken commentary, put together | A short video, labelled as made by AI | Coming next |
| – | A chatbot with memory and hand-over | Remembering the conversation, and passing it to a person | A chatbot that hands over with a summary | Coming next |
| – | A voice assistant on a laptop | Speech to text with faster-whisper, text to speech with Piper | A spoken question and answer, offline | Coming next |
| – | Evaluating an assistant | Golden sets, checks and measured numbers for a whole assistant | A report on an assistant, with numbers | Coming next |

The # column is the step number that the workshop shows: the module, a dot, and the step's place in the module. Planned lessons get theirs when they are written. Each module ends with a recap step: [Module 0's](course/exercises/04/README.md) is step 0.2 and [Module 1's](course/exercises/13/README.md) is step 1.4. Each goes back over what each step solved and what changes in production, and has no hands-on.

## Where this course fits

It sits on the path to becoming an AI engineer:

1. [Prompt engineering with local models](https://github.com/IcodeNet/icode-course-prompt-engineering): ask a model well, and measure the answers. This course builds on it.
2. [LangChain and LangGraph](https://github.com/IcodeNet/langchain-langgraph-course): build agents that use tools.
3. [AI Agents and Evals](https://github.com/IcodeNet/icode-course-agents-evals): test an agent with golden sets (cases with trusted answers), judges and traces.
4. [Classic ML and text analysis](https://github.com/IcodeNet/icode-course-ml-text): small models for numbers, labels, groups and text.
5. [Hosting models and synthetic data](https://github.com/IcodeNet/icode-course-models-data): invented data that is safe to share, and models that you host yourself.
6. **This course:** text, pictures, video and assistants from generative models, with a person in charge.
7. [AI governance: fairness, explainability and compliance](https://github.com/IcodeNet/icode-course-ai-governance): test models for unfair results, and keep the records that the rules ask for.

None of them is required first.

## What you need

- **Python 3.12 or later**, from [python.org](https://www.python.org/downloads/).
- **Node.js 22.13 or later**, with npm. You write Python; Node.js runs Icode Workshop.
- **Git.**
- **Optional: [Ollama](https://ollama.com/download)**, to try a lesson with a real model. `npm run local-model` checks it, starts it and downloads the course's model; it shows how to install Ollama if it is missing, and installs nothing itself. The tests never need it.

## Start

```sh
git clone https://github.com/IcodeNet/icode-course-genai-assistants.git
cd icode-course-genai-assistants/course
npm run help     # shows the set-up step by step; it only looks, so run it whenever you are unsure
npm run setup    # installs the course engine and a private Python environment in course/.venv
npm run doctor   # checks the engine, Node.js, Python and the pinned packages
npm start        # opens the workshop at http://127.0.0.1:5173
```

Run every `npm` command in the `course` folder. `npm run setup` installs the exact package versions from [`requirements.lock`](requirements.lock) into a virtual environment, a private folder of Python packages, so nothing is installed system-wide. If another program already uses one of the workshop's ports, `npm start` uses the next free port and prints the address to open.

Pick a lesson, edit **Your code**, then choose **Run tests**. Your work is saved in `course/.workshop/`, which git ignores. **Reset your code to the starter** brings the starter back and keeps a backup.

Each lesson ends with a program to run yourself:

```sh
cd course
source .venv/bin/activate                          # Windows: .venv\Scripts\activate
cd .workshop/tracks/python/playgrounds/10          # the step's folder: 10 for step 1.1
python main.py                                     # add --live to ask the real model, if you have set it up
```

### Run it in the cloud (GitHub Codespaces)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/IcodeNet/icode-course-genai-assistants)

The dev container comes with Node.js 22, Python 3.12 and Git. When the codespace is created it runs `cd course && npm run setup`; each time a client attaches, the workshop starts and opens in a browser tab (port 5173). Keep the forwarded ports private, the default. Ollama is not in the container, so the `--live` runs are for your own computer; the tests and the plain runs work in the codespace. A codespace runs under your own GitHub account and uses its monthly allowance ([how Codespaces use is measured](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces)). Stop it when you take a break. Your progress in `course/.workshop/` lives in the codespace, not in git, so pushing does not save it, and deleting the codespace deletes your progress. Before you delete it, download that folder or copy the files you want to keep.

## Course commands

From `course/`:

| Command | What it does |
|---|---|
| `npm run help` | A set-up tutorial in the terminal: shows what is done, explains each step and gives the next command. It changes nothing |
| `npm run setup` | Installs the engine and the Python environment |
| `npm run doctor` | Checks the engine, Node.js, Python and the packages, and whether Ollama has the course's model (a warning only) |
| `npm run local-model` | Optional: gets Ollama and the course's model, `qwen2.5:0.5b`, ready for the lessons' `--live` runs |
| `npm start` | Starts the workshop |
| `npm run validate` | Checks the course structure and the check questions |
| `npm test` | Checks that every starter fails and every solution passes |
| `npm run test:tools` | Unit tests for the course's runner scripts |
| `npm run certificate -- --name "Your name"` | Issues a certificate once every coding task passes |

From the repository root, with the course's environment active:

| Command | What it does |
|---|---|
| `python -m pytest` | Tests the stand-in model and the shared invented data in `src/course_support/` |
| `ruff check .` and `ruff format --check .` | Lint (finds likely mistakes) and checks the code layout |

## Continuous integration

[`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs on every push and pull request: the link checker's unit tests and a JSON check of the manifests (`verify`), then set-up, lint, the repository tests, the runner scripts' tests, `validate` and the engine acceptance (`course`). It downloads no model and needs no Ollama. [`.github/workflows/links.yml`](.github/workflows/links.yml) checks external links in changed Markdown files on pull requests, and every link once a week.

## Reporting a problem

In the workshop, the flag in each step header (**Report a problem with this step**) opens a new issue with the step and versions filled in. You can also open one from [Issues](https://github.com/IcodeNet/icode-course-genai-assistants/issues/new/choose). Never include keys, tokens or personal data.

## Licence

[MIT](LICENSE), copyright iCode.net Limited.
