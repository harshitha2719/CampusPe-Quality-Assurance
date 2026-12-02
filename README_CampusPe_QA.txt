CampusPe QA submission support files

1) Reviewed workbook
   CampusPe_QA_Workbook_Reviewed.xlsx

2) Selenium automation
   test_campuspe.py

Run automation (requires Python and Chrome):
   python -m pip install selenium pytest
   pytest -v test_campuspe.py

Important:
- The workbook distinguishes observed results from tests that remain unexecuted/blocked.
- Do not change Blocked/Not Executed to Pass without actually executing the test.
- Candidate bug reports are based on observations you previously described; screenshots are still needed.
- Selenium scripts are prepared but have NOT been run against the pre-production site here.
- If Jobs navigation requires login, test_2 may be skipped on the public homepage.
- The tests are non-destructive: they do not submit forms, alter accounts, apply to jobs, or bypass access controls.
