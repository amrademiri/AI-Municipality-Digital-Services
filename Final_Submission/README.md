# AI Municipality Digital Services — final reviewed release
Amra Demiri | Student ID 131969 | SEEU Tetovo

## Run on macOS (recommended Python 3.13)
Extract the ZIP. In VS Code choose File > Open Folder, select the `code` folder inside the extracted source archive, then Terminal > New Terminal. Check `pwd` and `ls`: you should see app.py and requirements.txt. Run each line separately:

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 test_final.py
python3 app.py
```

Open http://127.0.0.1:8000 in Safari or Chrome. Keep the terminal open. Stop with Control+C. If port 8000 is occupied, use `python3 app.py --port 8001` and open http://127.0.0.1:8001. Tested with Python 3.13.5 and scikit-learn 1.8.0. If installation fails on another Python version, install Python 3.13 from python.org and use `python3.13 -m venv .venv`. Do not open index.html by double-clicking: the browser needs the local server. On Windows activate with `.venv\Scripts\activate`.

## Demonstrate
1. Gostivar / Tax payment / Pay municipal property tax online using a debit card. -> Tax / Online.
2. Clear description and submit -> validation message (expected behavior).
3. Centar / Synthetic case 14 / Lexoni informacionin për afatet e tatimit të pronës -> Tax / Information.
4. Scroll to the synthetic comparison and KPI panel. Show the public service catalogue and source links separately.

## Evidence and datasets
- `code/Week6_Final_Test_Log.csv`: 56/56 functional checks, including 19 added checks.
- `code/Software_Defect_Retest.csv`: observed before/after behavior for four software defects and the new catalogue route.
- `code/Week6_Comparison.csv`, `Week6_Raw_Predictions.csv`, `Week6_Failure_Cases.csv`, `Week6_Defect_Retest.csv`, `Week6_KPIs.json`: measured evaluation, historical multilingual corrections and remaining prediction failures.
- `code/Week5_Test_Dataset.csv`: 36 reused synthetic cases (regression/demo). `Week6_New_Test_Dataset.csv`: 12 previously held-out synthetic cases, not used in training; now a known evaluation set.
- `code/public_service_catalog.csv`: ten public listings from official pages (two selected per municipality); descriptions paraphrased from retrieved page text, review date 2026-12-03. No transactions performed, no completeness/ranking claim. `Public_Catalogue_Output.json` contains actual predictions for the catalogue; topic reference labels are project-assigned, not independently verified. Not part of the synthetic benchmark.
- `code/topic_training.csv`, `level_training.csv`, `multilingual_training.csv`: original 25 topic, 18 level and 30 extra multilingual training examples. Model configuration unchanged from Week 5: word unigram/bigram TF-IDF and Multinomial Naive Bayes alpha=0.3.
- `evidence/`: screenshots and browser check log. UI loaded in browser with fetch bridged to actual HTTP server; direct browser navigation was blocked in the test environment. No testing on the student's Mac yet.

## Limitations and ethics
Functional checks are not classification accuracy. Both labels correct: 29/36 on regression and 6/12 on previously held-out synthetic cases. The model is not guaranteed correct. All results require human review; confidence is not calibrated. Official links do not confirm working transactions. There is no personal data collection, public deployment, login, independent field test, or production security audit. Never submit citizen data to the prototype. The synthetic comparison is not a real ranking. Review the original page, correct the CSV label if needed and rerun the evaluation; do not treat model predictions as verified facts.

AI-use disclosure: ChatGPT was used to help prepare the presentations and develop and debug parts of the Python code. It also provided substantial assistance with project planning, synthetic data preparation, testing and evaluation, documentation, and public-source research. AI-assisted outputs and their limitations are identified in this report; the student is responsible for reviewing the materials and explaining the implementation.

Optional browser-harness reproduction: install playwright in the virtual environment and run `python3 -m playwright install chromium`, then from the code folder run `python3 ../evidence/browser_harness.py`. This loads the UI with a local HTTP bridge for restricted test environments. The ordinary app does not require Playwright.
