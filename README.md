# DFAMiner - Phase Two

## 1. Project Overview

This project implements an educational simplified version of incremental construction and three-valued classification of a Three-Valued Deterministic Finite Automaton (3DFA) from labelled sample strings.

The implementation is inspired by the following research paper:

- **Title:** DFAMiner: Mining Minimal Separating DFAs from Labelled Samples
- **Authors:** Daniele Dell'Erba, Yong Li, and Sven Schewe
- **Conference / Year:** Formal Methods 2024 (Springer Nature)
- **DOI:** https://doi.org/10.1007/978-3-031-71177-0_4
- **Paper Link:** https://link.springer.com/chapter/10.1007/978-3-031-71177-0_4

## 2. Main Features

- Incremental construction of automaton states from labelled samples.
- Three-valued classification: Positive, Negative, and Unknown.
- State registration and merging.
- Explicit transition tracking.
- Self-loop detection and logging.
- Backtracking during state registration and path exploration.
- Cycle detection to prevent infinite recursive revisits.

## 3. Transitions, Self-Loops, and Backtracking

- **Transitions:** The implementation tracks transitions between states using input symbols.
- **Self-Loops:** A self-loop occurs when a state has a transition back to itself. The `get_self_loops()` function identifies these transitions.
- **Backtracking:** The `replace_or_register()` function handles recursive state registration and merging. The `backtrack_search_paths()` function performs depth-first path exploration and records backtracking steps.
- **Cycle Detection:** A recursion-path check prevents repeatedly visiting a state during recursive registration.

## 4. Simplifications and Differences from the Original Paper

The original DFAMiner framework uses more advanced techniques to search for minimal separating DFAs, including SAT/SMT-based methods and automata-learning techniques.

This project is an educational simplification. It uses incremental prefix-based construction and state merging on finite labelled string sets, implemented using Python's standard library. It does not implement the complete original DFAMiner framework or guarantee globally minimal separating automata.

## 5. Project Files

- `main.py` — Main implementation, including the State and DFAMiner classes.
- `test_dfaminer.py` — Automated unit tests.
- `sample_output.txt` — Sample inputs, classification results, and construction statistics.
- `test_results.txt` — Recorded test execution results.
- `.gitignore` — Files and folders excluded from Git tracking.

## 6. How to Run

Run the main program:

```bash
python main.py
```

Run the automated tests:

```bash
python -m unittest -v test_dfaminer.py
```

## 7. Testing Results

The project includes 8 automated unit tests covering:

1. Basic classification.
2. Unknown sample classification.
3. State merging.
4. Multiple samples.
5. Prefix samples.
6. Conflicting labels.
7. Transitions, self-loops, and backtracking.
8. Cycle handling during recursive state registration.

**Latest Test Result:**
- Total Tests: 8
- Passed: 8
- Failed: 0

## 8. Submission Information

- **Project:** Introduction to Theoretical Computer Science — Phase Two
- **Submission Type:** Individual Project
- **Submission Period:** December 7–12, 2026
- **Individual Discussion:** December 13, 2026

The final GitHub repository contains the implementation, documentation, test cases, and sample output.