# Workout Progress Tracker

Workout Progress Tracker is a Python program that runs in the terminal. It lets
you log weighted and bodyweight exercises, view your workout history, search by
exercise or date, and see your progress and personal records.

## How to run

Open the project folder in VS Code, then select **Terminal → New Terminal**.
Run this command:

```
python3 workout_tracker.py
```

Choose a number from the menu and press Enter. To add a workout, enter the
exercise name, date, number of sets, reps per set, and weight in pounds. Follow
the date format shown in the prompt. For a bodyweight exercise like push-ups,
press Enter at the weight prompt.

## Workout data

The program uses the workouts entered through the menu. It starts with an empty
history and creates `workouts.csv` when the first workout is saved. It loads
that file the next time it starts. No external dataset is needed.

For weighted exercises, the program measures progress in pounds. For bodyweight
exercises, it measures progress in reps per set. The progress screen shows the
first result, latest result, change, and personal record.

## Demo walkthrough

Run the program with a separate file for the demo:

```
python3 workout_tracker.py --file demo_workouts.csv
```

1. Choose `1` to add Bench Press. Try entering February 30, 2026, using the
   format shown in the date prompt. The program should reject the date and let
   you try again. Enter November 10, 2026, then log 3 sets of 8 reps at 95 lb.
2. Choose `1` again and add Bench Press on November 18, 2026. Enter 3 sets of
   8 reps at 115 lb.
3. Choose `3` and enter `Bench Press` to see both workouts. Choose `4` and
   enter November 18, 2026, in the format shown to see the workout from that day.
4. Choose `5` and enter `Bench Press`. The program should show a **+20 lb
   change** and a **115 lb personal record**.
5. Choose `1` and log Push-ups on November 18, 2026, with 3 sets and 12 reps.
   Press Enter at the weight prompt.
6. Choose `6` to quit. Run the same command again and choose `2`. The workout
   history should still show both Bench Press entries and the Push-ups entry.

## How to run the tests

The tracker runs with Python 3. The automated tests use `pytest`. To install
pytest and run the tests, enter these commands in the terminal:

```
python3 -m pip install pytest
python3 -m pytest -q
```

The tests cover input validation, searching, progress calculations, personal
records, and saving and loading workouts.

## Project files

| File | Purpose |
| --- | --- |
| `workout_tracker.py` | Runs the terminal menu and handles user input |
| `workout_logic.py` | Defines workout classes, validates inputs, searches workouts, and calculates progress |
| `workout_storage.py` | Saves workouts to a CSV file and loads saved entries |
| `test_workout_tracker.py` | Contains the automated tests |
| `README.md` | Explains how to run, demonstrate, and test the program |
