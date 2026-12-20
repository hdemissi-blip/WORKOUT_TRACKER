"""Tests for the Workout Progress Tracker."""

from datetime import date

import pytest

from workout_logic import (
    WeightedWorkoutEntry,
    WorkoutEntry,
    parse_date,
    parse_weight,
    positive_integer,
    progress_summary,
    search_workouts,
)
from workout_storage import load_workouts, save_workout
from workout_tracker import run_menu


def test_valid_inputs():
    assert parse_date("2026-11-18") == date(2026, 11, 18)
    assert positive_integer("3") == 3
    assert parse_weight("97.5") == 97.5
    assert parse_weight("") is None


@pytest.mark.parametrize("value", ["2026-02-30", "11/18/2026", "2026-1-01"])
def test_invalid_date(value):
    with pytest.raises(ValueError):
        parse_date(value)


@pytest.mark.parametrize("value", ["0", "-2", "2.5", "abc"])
def test_invalid_count(value):
    with pytest.raises(ValueError):
        positive_integer(value)


@pytest.mark.parametrize("value", ["-5", "nan", "inf", "heavy"])
def test_invalid_weight(value):
    with pytest.raises(ValueError):
        parse_weight(value)


def test_search_by_name_and_date():
    first = WorkoutEntry("Push-ups", date(2026, 11, 12), 3, 8)
    latest = WorkoutEntry("Push-ups", date(2026, 11, 18), 3, 10)
    other = WorkoutEntry("Sit-ups", latest.date, 3, 12)
    entries = [latest, first, other]

    assert search_workouts(entries, exercise=" PUsH-ups ") == [first, latest]
    assert search_workouts(entries, workout_date=latest.date) == [latest, other]
    assert search_workouts(entries, exercise="Squat") == []


def test_progress_and_personal_record():
    first = WeightedWorkoutEntry("Bench Press", date(2026, 11, 10), 3, 8, 95)
    best = WeightedWorkoutEntry("bench press", date(2026, 11, 15), 3, 8, 120)
    latest = WeightedWorkoutEntry("Bench Press", date(2026, 11, 18), 3, 8, 115)
    pushups = WorkoutEntry("Push-ups", latest.date, 3, 12)

    summary = progress_summary([latest, pushups, first, best])

    assert summary[("bench press", True)] == (95, 115, 20, 120)
    assert summary[("push-ups", False)] == (12, 12, 0, 12)


def test_save_and_reload(tmp_path):
    path = tmp_path / "workouts.csv"
    assert load_workouts(path) == []

    bodyweight = WorkoutEntry("Push-ups", date(2026, 11, 18), 3, 12)
    weighted = WeightedWorkoutEntry("Bench Press", bodyweight.date, 3, 8, 95)
    save_workout(path, bodyweight)
    save_workout(path, weighted)

    saved_bodyweight, saved_weighted = load_workouts(path)
    assert type(saved_bodyweight) is WorkoutEntry
    assert isinstance(saved_weighted, WeightedWorkoutEntry)
    assert vars(saved_bodyweight) == vars(bodyweight)
    assert vars(saved_weighted) == vars(weighted)


def test_menu_reprompts_and_saves(tmp_path, monkeypatch, capsys):
    path = tmp_path / "workouts.csv"
    answers = iter(["9", "1", "Push-ups", "2026-02-30", "2026-11-18",
                    "0", "3", "12", "", "5", "push-ups", "6"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    run_menu(path, [])

    output = capsys.readouterr().out
    assert "Choose a number from 1 to 6" in output
    assert "Enter a real calendar date" in output
    assert "Enter a whole number of at least 1" in output
    assert "Personal record: 12 reps per set" in output
    assert len(load_workouts(path)) == 1
    