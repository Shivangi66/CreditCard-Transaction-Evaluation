SYNTHETIC CARD TRANSACTION GENERATOR
====================================
 
Creates a CSV of made-up card transactions for practising data analysis
and fraud detection. All data is invented. Never add real or employer data.
 
 
HOW TO RUN
----------
Needs Python 3 only, with no extra packages.
 
  python -m transaction_insights.generate --rows 10000 --out data/transactions.csv
 
Options:
  --rows   Number of base transactions (default 10000, must be at least 1)
  --seed   Random seed (default 42). The same seed and rows give the same data.
  --out    Output file (default data/transactions.csv)
 
The file will have more than --rows transactions, because reversals and
velocity bursts are added on top. The defaults give 10,305.
 
 
COLUMNS
-------
  transaction_id   Unique ID (see "ID formats" below)
  cardholder_id    CH1000 to CH1499
  merchant         Invented merchant name
  category         groceries, dining, travel, electronics, utilities,
                   fashion or healthcare
  amount_inr       Amount, always in INR. Negative for reversal rows.
  timestamp        ISO 8601, no time zone. Starts from 1 Nov 2026 and
                   covers about 60 days.
  channel          online, pos or atm
  status           approved, declined or reversed
  currency_orig    Currency the customer paid in: INR, USD or MXN.
                   For information only; amount_inr is already in INR.
 
ID formats:
  TXN000123        Normal transaction
  TXN000123-R      Reversal of TXN000123
  VEL000012        Part of a velocity burst
 
 
PATTERNS IN THE DATA
--------------------
Amounts     Mostly small, with a few large ones.
Time        More transactions in the daytime than at night.
Reversals   About 2% of base transactions have status "reversed". Each has
            a matching "-R" row with the negative amount, up to 2 hours later.
Bursts      2% of cardholders (10 of 500) each make 8 to 15 small online
            payments (INR 1 to 100) within 10 minutes.
 
 
ANALYSIS TIPS
-------------
- To total spend, leave out only the "declined" rows. A reversed transaction
  and its "-R" row then cancel out. Keeping only "approved" rows would make
  the total too low.
- When testing fraud detection, don't use the VEL prefix as a signal, because
  it gives the answer away. Use it only to check your results.
 