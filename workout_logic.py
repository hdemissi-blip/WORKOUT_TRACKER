"""Workout entries, input validation, searches, and progress calculations."""

import math
import re
from datetime import date


def parse_date(value):
    """Convert a YYYY-MM-DD string into a calendar date."""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Use YYYY-MM-DD, for example 2026-11-18.")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError("Enter a real calendar date.") from None


def positive_integer(value):
    """Read a set or rep count."""
    if not re.fullmatch(r"[0-9]+", value) or int(value) < 1:
        raise ValueError("Enter a whole number of at least 1.")
    return int(value)


def parse_weight(value):
    """Read a weight in pounds, or None for bodyweight."""
    if not value:
        return None
    try:
        weight = float(value)
    except ValueError:
        raise ValueError("Enter a weight in pounds or leave it blank.") from None
    if not math.isfinite(weight) or weight < 0:
        raise ValueError("Enter a finite weight of 0 or more.")
    return weight


def exercise_name(value):
    """Remove extra spaces and check for an empty exercise name."""
    name = " ".join(value.split())
    if not name:
        raise ValueError("Enter an exercise name.")
    return name


class WorkoutEntry:
    """Store a bodyweight workout entry."""

    def __init__(self, exercise, workout_date, sets, reps):
        self.exercise = exercise
        self.date = workout_date
        self.sets = sets
        self.reps = reps
        self.weight = None

    def __str__(self):
        return (
            f"{self.date} | {self.exercise} | "
            f"{self.sets} sets x {self.reps} reps"
        )


class WeightedWorkoutEntry(WorkoutEntry):
    """Store a workout entry that includes a weight."""

    def __init__(self, exercise, workout_date, sets, reps, weight):
        super().__init__(exercise, workout_date, sets, reps)
        self.weight = weight

    def __str__(self):
        return f"{super().__str__()} | {self.weight:g} lb"


def search_workouts(entries, exercise=None, workout_date=None):
    """Return matching entries in date order."""
    name = exercise_name(exercise).casefold() if exercise is not None else None
    matches = [
        entry for entry in entries
        if (name is None or entry.exercise.casefold() == name)
        and (workout_date is None or entry.date == workout_date)
    ]
    return sorted(matches, key=lambda entry: entry.date)


def progress_summary(entries):
    """Compare first and latest results for each exercise and workout type."""
    grouped = {}
    for entry in sorted(entries, key=lambda entry: entry.date):
        weighted = entry.weight is not None
        key = (entry.exercise.casefold(), weighted)
        value = entry.weight if weighted else entry.reps
        grouped.setdefault(key, []).append(value)

    summaries = {}
    for key, values in grouped.items():
        summaries[key] = (values[0], values[-1], values[-1] - values[0], max(values))
    return summaries
