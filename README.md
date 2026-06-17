# Tender-detail-extractor

## ⚙️ Setup Instructions

1. Create and activate venv

2. Install libraries and dependencies:

```
pip install -r requirements.txt
```

3. Run pipeline

```
python main.py
```

4. Grab a cup of tea and relax... ☕

## ⏱ Time Spent

- Researching the problem at hand: ~1-2 hours
- Writing code: ~2-3 hours
- Writing README.md: ~15 minutes

## 📌 Assumptions

- lotId is derived from `ProcurementProject -> TypeCode`
- procedureType is derived from `TenderingProcess -> ProcedureCode`

I believe that I got the rest of the values correct, but I am not 100% sure.

## ⚠️ Limitations and Trade-offs

#### 1. Sequential processing

The pipeline processes files one at a time, which can be slow for large datasets.

#### 2. Hardcoded values

Country is fixed to ES

Currency is fixed to EUR

#### 3. Duplicate records

Some entries may appear multiple times across Atom files.

#### 4. Minimal error handling

The pipeline assumes relatively well-formed input data.

#### 5. No typed data model

Rows are currently represented as plain dictionaries instead of structured data classes.

## Notes

Due to time constrains AI was used to help write code faster. The code was then checked by myself and then cleaned. I do know what everything in here does, you can test me if you want ;).

F.Y.I. This project was made on windows 11. No Docker

P.S.
It took me ~30 min to get 20 rows in the csv
