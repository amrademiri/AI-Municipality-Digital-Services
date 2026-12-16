AI Municipality Digital Services - Week 3
Amra Demiri | 131969 | SEEU Tetovo

1. Extract this ZIP into a folder.
2. In a terminal, enter that folder.
3. Run: python -m pip install -r requirements.txt
4. Run: python app.py
5. Open http://127.0.0.1:8000 in your browser.
6. Click Classify service (default example), then Clear description and Classify again to show validation.
7. To reproduce tests, run: python test_prototype.py

The model uses 25 synthetic topic examples and 18 synthetic digital-level examples. The evaluation CSV contains 15 new synthetic records, three per municipality. It is not the original Week 2 CSV, and results are not a real service ranking. No website audit or multilingual model is implemented yet. No citizen data is needed. The server is local-only; do not expose it publicly. The browser screenshots were captured using a test harness that bridged requests to the real HTTP server because direct navigation was blocked in the execution environment.
