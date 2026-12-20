"""Track workouts from a terminal menu."""

import argparse
import csv
import math
import re
from datetime import date
from pathlib import Path


FIELDS = ("exercise", "date", "sets", "reps", "weight")


def parse_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Use YYYY-MM-DD, for example 2026-11-18.")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError("Enter a real calendar date.") from None


def positive_integer(value):
    if not re.fullmatch(r"[0-9]+", value) or int(value) < 1:
        raise ValueError("Enter a whole number of at least 1.")
    return int(value)


def parse_weight(value):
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
    name = " ".join(value.split())
    if not name:
        raise ValueError("Enter an exercise name.")
    return name


class WorkoutEntry:
    """Store a bodyweight workout."""

    def __init__(self, exercise, workout_date, sets, reps):
        self.exercise = exercise
        self.date = workout_date
        self.sets = sets
        self.reps = reps
        self.weight = None

    def __str__(self):
        return f"{self.date} | {self.exercise} | {self.sets} sets x {self.reps} reps"


class WeightedWorkoutEntry(WorkoutEntry):
    """Store a workout that includes weight in pounds."""

    def __init__(self, exercise, workout_date, sets, reps, weight):
        super().__init__(exercise, workout_date, sets, reps)
        self.weight = weight

    def __str__(self):
        return f"{super().__str__()} | {self.weight:g} lb"


def make_entry(name, workout_date, sets, reps, weight):
    if weight is None:
        return WorkoutEntry(name, workout_date, sets, reps)
    return WeightedWorkoutEntry(name, workout_date, sets, reps, weight)


def load_workouts(path):
    entries = []
    try:
        source = path.open(newline="", encoding="utf-8")
    except FileNotFoundError:
        return entries

    with source:
        reader = csv.DictReader(source, strict=True)
        if reader.fieldnames != list(FIELDS):
            raise ValueError("The workout file has an invalid header.")

        for row in reader:
            try:
                if None in row or any(row[field] is None for field in FIELDS):
                    raise ValueError("Wrong number of fields.")
                entry = make_entry(
                    exercise_name(row["exercise"]),
                    parse_date(row["date"]),
                    positive_integer(row["sets"]),
                    positive_integer(row["reps"]),
                    parse_weight(row["weight"]),
                )
            except ValueError as error:
                raise ValueError(f"Workout file row {reader.line_num}: {error}") from error
            entries.append(entry)
    return entries


def save_workout(path, entry):
    with path.open("a", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        if output.tell() == 0:
            writer.writerow(FIELDS)
        writer.writerow(
            [entry.exercise, entry.date, entry.sets, entry.reps, entry.weight]
        )


def search_workouts(entries, exercise=None, workout_date=None):
    name = exercise_name(exercise).casefold() if exercise is not None else None
    matches = [
        entry for entry in entries
        if (name is None or entry.exercise.casefold() == name)
        and (workout_date is None or entry.date == workout_date)
    ]
    return sorted(matches, key=lambda entry: entry.date)


def progress_summary(entries):
    grouped = {}
    for entry in sorted(entries, key=lambda entry: entry.date):
        weighted = entry.weight is not None
        key = (entry.exercise.casefold(), weighted)
        value = entry.weight if weighted else entry.reps
        grouped.setdefault(key, []).append(value)

    summaries = {}
    for key, values in grouped.items():
        first = values[0]
        latest = values[-1]
        summaries[key] = (first, latest, latest - first, max(values))
    return summaries


def ask(prompt, convert):
    while True:
        try:
            return convert(input(prompt).strip())
        except ValueError as error:
            print(error)


def add_workout(path, entries):
    name = ask("Exercise name: ", exercise_name)
    workout_date = ask("Date (YYYY-MM-DD): ", parse_date)
    sets = ask("Sets: ", positive_integer)
    reps = ask("Reps per set: ", positive_integer)
    weight = ask("Weight in lb (Enter for bodyweight): ", parse_weight)
    entry = make_entry(name, workout_date, sets, reps, weight)

    try:
        save_workout(path, entry)
    except OSError as error:
        print(f"Could not save the workout: {error}")
        return

    entries.append(entry)
    print("Workout saved.")


def show_entries(entries):
    if not entries:
        print("No workouts found.")
    for entry in entries:
        print(entry)


def show_progress(entries):
    names = {entry.exercise.casefold() for entry in entries}
    if not names:
        print("No workouts found.")
        return

    print("Exercises:", ", ".join(sorted(names)))
    name = ask("Exercise name: ", exercise_name)
    matches = search_workouts(entries, exercise=name)
    if not matches:
        print("No workouts found.")
        return

    for (_, weighted), results in progress_summary(matches).items():
        first, latest, change, record = results
        unit = "lb" if weighted else "reps per set"
        print(f"First: {first:g} {unit} | Latest: {latest:g} {unit}")
        print(f"Change: {change:+g} {unit} | Personal record: {record:g} {unit}")


def run_menu(path, entries):
    print("Workout Progress Tracker")
    while True:
        print("\n1. Add workout\n2. View history\n3. Search by exercise")
        print("4. Search by date\n5. View progress\n6. Quit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_workout(path, entries)
        elif choice == "2":
            show_entries(search_workouts(entries))
        elif choice == "3":
            name = ask("Exercise name: ", exercise_name)
            show_entries(search_workouts(entries, exercise=name))
        elif choice == "4":
            workout_date = ask("Date (YYYY-MM-DD): ", parse_date)
            show_entries(search_workouts(entries, workout_date=workout_date))
        elif choice == "5":
            show_progress(entries)
        elif choice == "6":
            print("Goodbye!")
            return
        else:
            print("Choose a number from 1 to 6.")


def main():
    parser = argparse.ArgumentParser(description="Log workouts and track progress.")
    parser.add_argument("--file", type=Path, default=Path("workouts.csv"))
    args = parser.parse_args()

    try:
        entries = load_workouts(args.file)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Could not load workout history: {error}\n")

    try:
        run_menu(args.file, entries)
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye!")


if __name__ == "__main__":
    main()
    