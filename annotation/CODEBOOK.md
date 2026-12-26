# Codebook

Each pair shows a benchmark question and a training question. Decide one thing.
**If a model had seen the training question with its solution, would it have seen this benchmark question?**

Judge the mathematics and ignore the wording. Do not search for the problem, do not solve it unless you must, and move on after about a minute.

| Key | Label | Meaning |
|---|---|---|
| 1 | `same` | The same mathematical problem, asking for the same thing |
| 2 | `altered` | Clearly the same template, but a number, condition or requested quantity changed the problem |
| 3 | `different` | Another problem, even if the topic, opening or stock phrases match |
| 4 | `unsure` | You cannot decide in about a minute, or the text is too damaged |

## Examples

| Benchmark question | Training question | Label |
|---|---|---|
| Find the sum of all primes below 20. | Berechne die Summe aller Primzahlen kleiner als 20. | `same` |
| Tom has 3 red and 5 blue balls and draws two. Find the probability that both are red. | An urn holds 3 red and 5 blue marbles. Two are drawn without replacement. What is the chance of two reds? Put the answer in a box. | `same` |
| Find the sum of all primes below 20. | Find the sum of all primes below 30. | `altered` |
| Find the area of the triangle with sides 5, 12, 13. | Find the inradius of the triangle with sides 5, 12, 13. | `altered` |
| The probability is m/n in lowest terms. Find m + n. (dice) | The probability is m/n in lowest terms. Find m + n. (cards) | `different` |

## Edge cases

- **Packaging of the answer.** "Find the probability" and "the probability is m/n, find m + n" ask for the same quantity, so `same`. The same goes for added answer choices, a boxed-answer instruction, hints, or a request for steps.
- **Longer prompt.** If the benchmark question sits whole inside a longer text, `same`.
- **Several parts.** If one part of the training question is the benchmark question, `same`. If the training question has only some of the parts the benchmark asks, `altered`, with the note "partial".
- **Proof and answer versions.** "Find the minimum" and "prove that the minimum is 5" are `same` if they concern the same claim. Add the note "proof".
- **Names, letters and stories.** New names, variables or scenery with the same numbers and structure are `same`.
- **Generalised or specialised.** "For n = 10" against "for every n" is `altered`.
- **Small changes in a condition.** Read inequalities, absolute values, "distinct", "positive" and "at most" with care. |x| < 1 against x < 1 is `altered`. Changed numbers are `altered` even if the answer happens to agree. A condition restated in an equivalent way is `same`.
- **Lost formatting.** If 2^10 has plainly become 210, or a figure is missing, but it is evidently the same problem, `same`, with the note "damaged".
- **Truncated text.** If what is left settles the problem and the question asked, label it as usual. If the missing part could change the label, `unsure`.
- **Shared method only.** Two problems solved by the same trick are `different`. For `altered` you should be able to turn one into the other by swapping a few numbers, a condition or the last sentence.
