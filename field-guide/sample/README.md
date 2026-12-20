# Would this pass?

The two fictional exports in this exercise use the exact text of each ID. Keep leading zeroes. If opening the CSV in a spreadsheet, import the first column as text.

1. Compare [left.csv](left.csv) with [right.json](right.json).
2. Flag every key that appears more than once in a file. Skip value comparisons for that key.
3. Check for keys missing from either file. For keys occurring once in both files, compare the numeric quantities.
4. Record each affected key, issue and the observed values. An empty cell means missing. A comma separates multiple observations for the same key in input order.
5. Compare your result with [answer.csv](answer.csv). The order of the report rows does not matter.

The answer has four distinct affected keys. Keeping the two forms of 7 separate changes the result. Both source files are intentionally small enough to check by hand.
