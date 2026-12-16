AI Municipality Digital Services – Week 4
Amra Demiri | 131969 | SEEU Tetovo

Extract the archive. Open a terminal in this folder.
1. python -m pip install -r requirements.txt
2. python test_week4.py
3. python app.py
4. Open http://127.0.0.1:8000 and scroll to Week 4 evaluation report.

The Week 3 classifier and data are retained. report.py adds exact normalized duplicate exclusion, predicted counts, online shares and review flags. The 15 English records are reused regression data; language_probe.csv contains four new synthetic probes. Results are not real municipality totals. source_audit.csv contains an initial official-page review, not proof of successful transactions. Confidence is an uncalibrated model score; 0.60 is a proposed review threshold. Every prediction requires manual source verification. No user accounts, citizen data or public deployment. Correction requires an authorized human to review the source, edit the dataset and rerun the report; a dedicated audit UI is not implemented.
