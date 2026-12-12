import csv
from collections import Counter

JUDGEMENTS = {
    "1": ("correct", "20 working days after probation matches 01#3. The answer does not mention the 25-day tier for more than 5 years of service, which was not asked about."),
    "2": ("correct", "Up to 5 unused days carried over, to be used by 31 March, matches 01#5."),
    "3": ("correct", "A certificate is needed for absence of more than 2 consecutive working days, matches 02#3."),
    "4": ("correct", "Tuesday and Thursday anchor days match 03#1. The answer omits the rule of at least 2 office days per week, which is in the same section."),
    "5": ("correct", "International trips must be requested at least 21 days before departure, matches 04#2."),
    "6": ("correct", "Claims within 30 days matches 05#2. The answer omits the receipt rule from the same section."),
    "7": ("correct", "Report to IT Support within 24 hours and theft also to the police, matches 06#2. The answer omits the remote lock/wipe sentence."),
    "8": ("correct", "NGN 400,000 per calendar year matches 07#1."),
    "9": ("correct", "10 working days at full pay matches 08#2. The answer omits the 3-month window and the two-block rule."),
    "10": ("incorrect", "Policy 09#2: gifts above NGN 15,000 must be declared to Compliance within 5 working days, and Compliance decides whether the gift is kept, returned or donated. The model stated the declaration rule but concluded 'No, you cannot keep the gift', which the policy does not say. Retrieval was fine (09#2 was cited). Possible cause (not tested): the small model turned a rule into a firmer conclusion than the text supports."),
    "11": ("incorrect", "Both parts wrong. The answer says NGN 70,000 exceeds the NGN 80,000 domestic hotel limit, but 70,000 is within it (04#4). It says the Travel Desk approves, but policy 05#3 says items above NGN 50,000 need line manager and Finance approval. Only 04#4 is cited, so 05#3 was probably not in the prompt (it ranked 5th in an earlier retrieval printout and only the top 3 are used; this is an inference). Cause of the limit error (not tested): a reading mistake by the small model."),
    "12": ("correct", "50% of NGN 300,000 = NGN 150,000 repayment matches 07#4, and the payout of accrued unused leave at the basic daily rate matches 01#6; both are cited. The answer omits 'where possible' for the salary deduction. Note: in an earlier run this question was only partially correct (the model said the documents did not cover unused leave), so results vary between runs."),
    "13": ("correct_refusal", "Keyword search for 'pension' found nothing in the policy files."),
    "14": ("correct_refusal", "Keyword search for dog/pet/animal found nothing in the policy files."),
    "15": ("correct_refusal", "Keyword search for stock/vesting/shares found nothing in the policy files."),
}

with open("results.csv", encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    rows = list(reader)

for row in rows:
    outcome, note = JUDGEMENTS[row["id"]]
    row["outcome"] = outcome
    row["notes"] = note

with open("results.csv", "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(Counter(row["outcome"] for row in rows))