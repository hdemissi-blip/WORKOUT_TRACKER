"""Read and save workout entries in a CSV file."""

import csv

from workout_logic import (
    WeightedWorkoutEntry,
    WorkoutEntry,
    exercise_name,
    parse_date,
    parse_weight,
    positive_integer,
)


FIELDS = ("exercise", "date", "sets", "reps", "weight")


def load_workouts(path):
    """Load entries from CSV. A missing file means the history is empty."""
    try:
        source = path.open(newline="", encoding="utf-8")
    except FileNotFoundError:
        return []

    entries = []
    with source:
        reader = csv.DictReader(source, strict=True)
        if reader.fieldnames != list(FIELDS):
            raise ValueError("The workout file has an invalid header.")
        for row in reader:
            try:
                if None in row or any(row[field] is None for field in FIELDS):
                    raise ValueError("Wrong number of fields.")
                details = (
                    exercise_name(row["exercise"]),
                    parse_date(row["date"]),
                    positive_integer(row["sets"]),
                    positive_integer(row["reps"]),
                )
                weight = parse_weight(row["weight"])
            except ValueError as error:
                raise ValueError(f"Workout file row {reader.line_num}: {error}") from error

            if weight is None:
                entries.append(WorkoutEntry(*details))
            else:
                entries.append(WeightedWorkoutEntry(*details, weight))
    return entries


def save_workout(path, entry):
    """Append one entry to the CSV file."""
    with path.open("a", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        if output.tell() == 0:
            writer.writerow(FIELDS)
        writer.writerow([entry.exercise, entry.date, entry.sets,
                         entry.reps, entry.weight])
        