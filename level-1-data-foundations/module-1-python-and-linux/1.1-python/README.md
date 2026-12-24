# Topic 1.1 — Python

**Module:** Python & Linux
**Level:** 1 — Data Foundations
**Member:** Deep Nikhil Raj

---

## What I Built

A CSV-to-JSON data cleaning pipeline using Python classes, input validation and error logging.

The script reads a customer CSV file, validates every row against 5 rules, saves all clean records as JSON and logs every rejection with its line number and reason to `cleaning.log`.

**File:** `data_cleaning_csv_to_json.ipynb`

---

## Flow

```
Read CSV → Validate each row → Keep valid rows → Save JSON → Verify JSON
```

---

## Validation Rules

| Field | Rule |
|-------|------|
| `customer_id` | Must be a positive integer, no duplicates |
| `name` | Cannot be empty |
| `email` | Must match standard email format |
| `age` | Must be an integer between 0 and 120 |
| `signup_date` | Must be in `YYYY-MM-DD` format |

---

## Results

- **13 valid rows** saved to `clean_customer_records.json`
- **18 rows rejected** — reasons logged in `cleaning.log`

Sample rejections:
- Line 7: `age '25.5' is not a number`
- Line 8: `email 'neha agarwal@example.com' is not valid`
- Line 16: `duplicate customer_id 105`

---

## How to Run

1. Place `customer_records.csv` in a folder of your choice
2. Update `INPUT_FILE` and `OUTPUT_FILE` paths in the last cell
3. Run all cells top to bottom in Jupyter

---

## Tasks

- [x] Complete assignment
- [x] Add notes and results
- [x] Submit for review
