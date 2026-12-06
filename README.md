# Predicting Surgical Delays at Royal Columbian Hospital

**CSIS 4260: Special Topics in Data Analytics | Group 19**
Christina Francke, Ibrahim Hanif, Anmol Kaur

**Live dashboard:** https://surgerydelayprediction.streamlit.app/

---

## About this project

Operating rooms are expensive and the schedule is tight, so when one surgery starts late, everything after it gets pushed back. We wanted to know whether the information a scheduler already has before a surgery begins (which procedure, which room, which weekday and what start time) can tell us how likely that case is to be delayed.

To test that, we built a model that gives each scheduled case a delay risk score, and we put it into a small web dashboard. You pick a procedure, a room, a weekday and a start time, and the dashboard shows the estimated risk. A second tab shows how delay rates differ by weekday, start hour and room.

## The data

The data come from Royal Columbian Hospital (RCH) and were provided for academic use in this course. RCH anonymized the records before sharing them, so procedures, operating rooms and cases appear only as codes (for example PROC-xxxxxx and OR-xxxx). There are three files covering one year:

| File | Rows | What it contains |
|---|---|---|
| Case Delay | 3,569 | One row per delay event: the reason, the minutes lost, the room and the procedure |
| Preop | 12,030 | The timeline of each case: preop, anesthesia, procedure and recovery durations |
| Post | 11,106 | Recovery-stage records, plus the scheduled weekday and scheduled start time |

The delay file only lists cases that were delayed. There is no separate list of on-time cases, so we defined the outcome like this: a case counts as **delayed** if its ST ID appears in the delay file, and **not delayed** otherwise.

## What we did

**Cleaning.** We removed one column that was completely empty, dropped exact duplicate rows, and treated impossible durations (negative values, or more than 24 hours) as missing.

**Joining.** The Post file has no ST ID, so we linked it to the Preop file using Visit Number plus Procedure Code. About 92% of cases matched, which gave us the weekday and start time. We kept the cases where both were available, leaving 10,949 cases. Of these, about 43.6% were delayed.

**Features.** We only used information that is known before the surgery starts: procedure code, operating room, weekday, a weekend flag, start time, and an expected duration (the average procedure length for that procedure code, calculated from training data only). Anything recorded during or after the surgery was left out, because it would give the model the answer in advance.

**Train and test split.** We held back 20% of the cases for testing (8,724 for training, 2,225 for testing). We split by ST ID rather than by row, because rows with the same ST ID share the same outcome, and splitting them across both sets would make the results look better than they really are. We confirmed that no ST ID appears in both sets.

**Models.** We compared three models from scikit-learn: Logistic Regression as a simple baseline, Random Forest, and Gradient Boosting. Because delayed cases are the minority, we used balanced class weights. Rare procedure codes (fewer than 30 cases) were grouped together so the model would not memorize them.

## Results

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Logistic Regression | 0.701 | 0.614 | 0.826 | 0.705 | 0.797 |
| Random Forest | 0.739 | 0.671 | 0.775 | 0.720 | 0.846 |
| Gradient Boosting | 0.741 | 0.680 | 0.756 | 0.716 | 0.851 |

A model that always guessed "not delayed" would be right 56.9% of the time on the test set, so all three models do clearly better than that. Gradient Boosting scored the highest ROC-AUC (0.851) and is the model used in the dashboard. Random Forest was very close, so the difference between the two is small.

## What seems to matter

Start time was by far the most important feature, followed by the weekend flag and the weekday. Procedure code and room contributed much less, and expected duration added almost nothing. In the data, delay rates were close to zero on Saturdays and Sundays, and first-case start times such as 7:45 and 8:45 had very high delay rates. We would describe these as patterns in the data, not as causes.

## The dashboard

The dashboard is built with Streamlit. The first tab takes the four inputs and shows the estimated risk, a Low, Medium or High label, and the typical procedure length. The second tab shows delay rates by weekday, start hour and room.

A note on the numbers: because we trained with balanced class weights, the percentage shown should be read as a relative risk score and not as an exact probability. The Low, Medium and High bands (under 30%, 30 to 60%, over 60%) are display choices we made, not clinically validated thresholds.

## Limitations

- **The outcome label is approximate.** The delay file links to cases through ST ID, and one ST ID can cover more than one row in the Preop file. A delay recorded for one case may therefore mark related cases as delayed too. This is why the delay rate is about 28% when counted per ST ID but about 42% when counted per row.
- **Start time may partly reflect how delays are recorded.** Some of its strength could come from recording practices and scheduling patterns, not from the time itself.
- **Delay reasons we cannot see in advance.** Many delays, such as missing consent or an emergency bumping a case, are hard to predict from procedure, room and time alone.
- **One hospital, one year.** We did not test how well this works at other sites or in other years, and we did not tune the models beyond their default settings.
- **Not for real scheduling decisions.** This is a course project. It has not been validated for clinical or operational use.

## Data privacy

To keep the data protected, this repository does not include the raw data or the cleaned modeling dataset. The notebooks never display individual records; they only show structure (column names, types, missing-value rates) and aggregate results. Only the trained model and aggregate summary statistics (delay rates by weekday, hour and room) are published. For this reason the notebooks show our full method but cannot be re-run without access to the original files.

## Files

| File | Purpose |
|---|---|
| `01_load_and_clean.ipynb` | Loading, cleaning, joining and creating the delay label |
| `02_models.ipynb` | Exploration, train/test split, model comparison and saving the model |
| `app.py` | The Streamlit dashboard |
| `delay_model.joblib` | The saved trained model |
| `summary/` | Aggregate delay rates used by the dashboard charts |
| `requirements.txt` | Python packages needed to run the dashboard |

## Running the dashboard on your computer

```
pip install -r requirements.txt
streamlit run app.py
```

## Tools

Python, pandas, scikit-learn, Plotly, Streamlit, Jupyter notebooks in VS Code, and GitHub.