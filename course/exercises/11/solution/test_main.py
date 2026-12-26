"""Tests for lesson 2. They use invented numbers and a small invented layer, and need no model and no download."""

import numpy as np
import pytest

from main import (
    EPOCHS,
    MIN_EXAMPLES,
    TRAINING_COST_FACTOR,
    adapter_output,
    break_even_requests,
    choose_approach,
    demo_task,
    fit_adapter,
    lora_parameters,
)


def test_lora_trains_rank_times_inputs_plus_outputs():
    assert lora_parameters(1024, 1024, 8) == 16_384
    assert lora_parameters(10, 20, 1) == 30


def test_a_rank_below_one_is_an_error():
    with pytest.raises(ValueError, match="rank must be at least 1"):
        lora_parameters(10, 10, 0)


def test_an_add_on_with_b_at_zero_changes_nothing():
    rng = np.random.default_rng(1)
    x, weight, a = rng.normal(size=(5, 4)), rng.normal(size=(3, 4)), rng.normal(size=(2, 4))
    assert np.allclose(adapter_output(x, weight, a, np.zeros((3, 2)), alpha=2), x @ weight.T)


def test_the_add_on_is_scaled_by_alpha_over_rank():
    x, weight = np.ones((1, 2)), np.zeros((1, 2))
    a, b = np.ones((2, 2)), np.ones((1, 2))
    # x @ a.T @ b.T is 4; alpha / rank is 1 / 2.
    assert np.allclose(adapter_output(x, weight, a, b, alpha=1), [[2.0]])


def test_break_even_is_the_training_cost_over_the_saving_rounded_up():
    cost = 100 * 10 * EPOCHS * TRAINING_COST_FACTOR
    assert break_even_requests(7, 100, 10) == -(-cost // 7)
    assert break_even_requests(cost, 100, 10) == 1


def test_with_no_saving_fine_tuning_never_pays():
    assert break_even_requests(0, 100, 10) is None


def need(**changes):
    base = {
        "facts_change": False,
        "prompt_meets_target": False,
        "labelled_examples": 500,
        "requests": 10_000,
        "extra_prompt_words": 400,
        "words_per_example": 80,
    }
    return base | changes


def test_changing_facts_go_in_the_prompt():
    assert choose_approach(need(facts_change=True, prompt_meets_target=True))[0] == "prompt with the facts"


def test_a_prompt_that_meets_the_target_is_kept():
    assert choose_approach(need(prompt_meets_target=True)) == ("prompt", "a prompt already meets the target")


def test_too_few_examples_means_a_prompt_and_more_examples():
    assert choose_approach(need(labelled_examples=MIN_EXAMPLES - 1)) == (
        "prompt",
        f"too few examples to fine-tune: collect at least {MIN_EXAMPLES}",
    )


def test_fine_tuning_that_does_not_pay_back_is_not_chosen():
    assert choose_approach(need(requests=40)) == ("prompt", "fine-tuning would not pay back within 40 requests")
    assert choose_approach(need(extra_prompt_words=0))[0] == "prompt"


def test_fine_tuning_that_pays_back_is_chosen():
    even = break_even_requests(400, 500, 80)
    assert choose_approach(need()) == ("fine-tune", f"pays back after {even} of 10000 requests")


def test_an_add_on_of_the_task_rank_learns_the_task_and_a_smaller_one_cannot():
    weight, x, y = demo_task()
    too_small, right = fit_adapter(weight, x, y, rank=1), fit_adapter(weight, x, y, rank=2)
    assert right["after"] < 0.01 * right["before"]
    assert too_small["after"] > 0.2 * too_small["before"]
    assert right["trained"] == 2 * too_small["trained"]
