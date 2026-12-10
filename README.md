
# DFAMiner - Phase Two

## 1. Project Overview

This project is an educational Python implementation inspired by the research paper:

**DFAMiner: Mining Minimal Separating DFAs from Labelled Samples**

The project demonstrates incremental construction of a Three-Valued Deterministic Finite Automaton (3DFA) using labelled positive and negative samples.

The automaton classifies input strings into three categories:
- Positive
- Negative
- Unknown

## 2. Research Paper Information

- **Title:** DFAMiner: Mining Minimal Separating DFAs from Labelled Samples
- **Authors:** Daniele Dell'Erba, Yong Li, and Sven Schewe
- **Conference:** Formal Methods 2024
- **Publisher:** Springer Nature
- **Publication Year:** 2024
- **DOI:** https://doi.org/10.1007/978-3-031-71177-0_4
- **Paper Link:** https://link.springer.com/chapter/10.1007/978-3-031-71177-0_4

## 3. Project Objectives

- Understand the main concepts of DFA and labelled samples.
- Construct an automaton from positive and negative examples.
- Apply incremental construction using common prefixes.
- Merge equivalent states using a register.
- Classify input strings.
- Test the implementation using different test cases.

## 4. Technologies Used

- Python 3
- Visual Studio Code
- Python unittest library

## 5. Main Features

- Positive and negative sample processing.
- Lexicographical sorting of labelled samples.
- Common prefix detection.
- Incremental state construction.
- Equivalent state merging.
- Three-valued classification.
- Automated testing.

## 6. Sample Input

Positive Samples:
- 000
- 001

Negative Samples:
- 10

## 7. Sample Output

| Input | Expected Classification |
|-------|-------------------------|
| 000   | Positive                |
| 001   | Positive                |
| 10    | Negative                |
| 11    | Unknown                 |

## 8. Construction Statistics

For the example above:

- States Created: 7
- Final States: 6
- States Merged: 1

## 9. Project Structure

DFAMiner_Phase2/
- main.py
- test_dfaminer.py
- README.md
- sample_output.txt

## 10. How to Run the Project

Run the main program:

```bash
python main.py
```

Run the automated tests:

```bash
python -m unittest -v
```

## 11. Testing

The project includes six automated tests:

1. Basic positive and negative classification.
2. Unknown sample classification.
3. Equivalent state merging.
4. Different sample combinations.
5. Prefix sample handling.
6. Conflicting label detection.

All six tests passed successfully in the current test run.

## 12. Implementation Limitations

This project is an educational and simplified implementation inspired by the original research paper.

It demonstrates incremental construction, common prefix processing, and equivalent state merging.

However, it does not implement the complete original DFAMiner system or its SAT-based minimization procedure.

## 13. Conclusion

This project provides a practical demonstration of automata theory concepts and an educational implementation inspired by the DFAMiner research.

It helps illustrate how labelled samples can be used to construct and simplify a three-valued automaton.
