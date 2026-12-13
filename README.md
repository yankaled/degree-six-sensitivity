# Boolean sensitivity at degree six

**A Boolean function of real degree at most six can be sensitive to at most 19 bits at any input.** The same bound holds for block sensitivity.

[Read the proof (PDF)](paper/proof.pdf) · [Check the arithmetic](verify.py) · [Inspect the certificate](squares.json)

## What does 19 mean?

Think of a switchboard with a single light. Set the switches however you like. Now flip one switch at a time, always returning to the original setting. The number of individual flips that change the light is the **sensitivity** at that setting.

The function has degree at most six if its output can be written as a real multilinear polynomial in which each term uses at most six switches. Under this condition, even a switchboard with thousands of switches cannot have 20 sensitive switches at once.

The proof leaves open whether **19 is attainable**. [Epoch AI’s construction problem](https://epoch.ai/frontiermath/open-problems/degree-sensitivity-boolean) asks for sensitivity greater than $6^{\log_3 6}\approx 18.58$ at degree six. That leaves 19 as the only value that could meet the target at this degree.

## The contradiction in three steps

Suppose 20 bits are sensitive. We can label the starting input “all zeros” and its output 0. Flipping any one bit gives 1. Now flip three bits at a time. Call a set of three bits a **zero triple** if the output returns to 0.

1. **Count zero triples.** Of the 1,140 triples, at least 408 must be zero triples. Call their number $D$.
2. **Look at four bits together.** Each group of four contains four triples. No group can contain four zero triples. At most 30 groups can contain exactly three. Call the number of those groups $B$.
3. **Check the two counts together.** A sum of 54 squares gives a strict upper bound on a weighted count. The first two steps force that same count to be at least 402.

![Each panel shows the four triples ABC, ABD, ACD and BCD. Two zero triples require no extra cost. Three can occur on at most 30 quartets. Four are impossible.](paper/quartets.png)

Blue marks a zero triple. For example, the middle panel contributes one to $B$ because ABC, ABD and ACD are zero triples and BCD is not.

$$
402 = 408 - 30/5 \;\le\; D - B/5 \;<\; 402.
$$

The last step only needs groups of **six** bits. The verifier checks all allowed patterns on six labeled vertices, grouping patterns that differ only by relabeling. The [proof](paper/proof.pdf) explains why averaging these local checks gives a bound for all 20 bits.

## Run the checks

Use Python 3.10 or newer with assertions enabled. The main check uses only the standard library.

```sh
git clone https://github.com/yankaled/degree-six-sensitivity.git
cd degree-six-sensitivity
python3 verify.py
```

A successful run prints eight rows of layer counts and ends with

```text
Layer check passed. Eight profiles remain.
Checked 964 types covering 477,965 labeled systems.
Maximum corrected score = 62739475353/156250000 < 402.
Certificate passed. D - B/5 < 402 contradicts D >= 408 and B <= 30.
```

For a second check of the six-vertex inequality, run `python3 audit.py` with a C++17 compiler such as Clang or GCC. It compiles [audit.cpp](audit.cpp) in a temporary directory, enables signed-overflow checks and visits every labeled system directly. Both implementations use exact integers and the same [54 vectors](squares.json). Neither requires an optimizer.

## Scope and related work

The [paper](paper/proof.pdf) gives the mathematical reductions. The programs check the finite calculations using a certificate of 54 squares. To rebuild the [LaTeX source](paper/proof.tex), run `cd paper && latexmk -pdf proof.tex`.

[A defect bound for fully sensitive Boolean sextics](https://github.com/YCTS-otree/boolean-degree-six-bound/blob/faaf0dcf1edcb551be52d75e7adfaa32477b462b/PROOF.md) gives a separate proof of the same bound.

For background, see [Tao’s degree–sensitivity notes](https://teorth.github.io/optimizationproblems/constants/37a.html), [Wei’s formalization of low-degree bounds](https://github.com/exusiaiwei/degree-sensitivity-lean) and [Eriksson’s work on integral Fourier coefficients](https://airr.science/papers/ARR-2026-783NR17VBE9XSVWM/versions/v1/).

## Acknowledgment and citation

This work was developed with assistance from OpenAI Codex (GPT-6.3 Astra). Corrections are welcome.

[*Boolean sensitivity at degree six*](https://github.com/yankaled/degree-six-sensitivity/tree/v1.0.0). Research manuscript, version 1.0.0, 13 December 2026.
