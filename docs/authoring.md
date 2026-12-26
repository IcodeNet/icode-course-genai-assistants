# Authoring this course

How steps are numbered in this course. The full authoring guide, for adding modules, steps and recaps, is [`docs/authoring.md` in icode-course-template](https://github.com/IcodeNet/icode-course-template/blob/main/docs/authoring.md), and the engine's own reference is `docs/course-authoring.md` in the [Icode Workshop repository](https://github.com/IcodeNet/Icode-workshop).

## Step numbers

Learners see step numbers within each module (`0.1`, `1.1`): the number at the start of the module title, a dot, and the step's position in the module. Folder IDs are internal two-digit IDs, unique across the course.

The rule for folder IDs: a block per module, ascending, recap last; never reuse an ID a published course has used, so gaps are fine. Each module owns the block `M0`–`M9`, where M is its number (Module 1 owns `10`–`19`, Module 2 owns `20`–`29`). Its recap is the module's last step. Once a course is published, keep its step IDs. Step IDs rise in order within a module; only the recap may sit out of order. Never reuse an ID a published course has used. To add a step later, pick an unused ID that keeps the order. Numbering steps with spare IDs between them (for example `10`, `12`, `14`) leaves room. The engine keeps a learner's saved code, completion and recap answers under the step ID: renumbering a published step loses them, and reusing an old ID shows one step's saved work on another. Write a step as its learner number, such as step 1.2, and give the folder ID only where a path needs it.

## Add a module

1. Reserve the block of step IDs for it (for example `20`–`29` for Module 2).
2. Add the module to `modules` in `course/course.json`. Its title starts with its number: `"Module 2 · Evaluation"`.
3. Add its steps, ending with one recap.

## IDs this course has used

`00`, `01`, `02`, `03`, `04`, `09`, `10`, `11`, `12` and `13`. Module 0 uses `00` and `04`; Module 1 uses `10`–`13`. The others are retired: never give them to a new step. Module 2 starts at `20` and Module 3 at `30`.
