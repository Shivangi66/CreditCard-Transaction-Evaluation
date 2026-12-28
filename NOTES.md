# My Week 1 notes

One line per new Python idea, in my own words, plus a Java/PL-SQL parallel where I can find one.

- `random.Random(seed)` takes a seed value, so the same code and inputs produce the same results every time. Java parallel: `new Random(42)`.
- `open()` opens a file for writing, like `UTL_FILE.FOPEN` in PL/SQL. `csv.DictWriter` then writes each dictionary as a CSV row, so I don't have to join columns with commas myself.