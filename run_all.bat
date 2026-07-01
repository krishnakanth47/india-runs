@echo off
echo ========================================================
echo TalentRank AI — Automated Runner
echo ========================================================
echo.
echo Changing directory to TalentRank-AI...
cd /d "%~dp0\TalentRank-AI"

echo.
echo 1. Checking dependencies...
pip install -r requirements.txt --quiet

echo.
echo 2. Ensuring models are downloaded...
python setup_models.py

echo.
echo 3. Running TalentRank Pipeline...
python rank.py --candidates ./data/candidates.jsonl --out ./output/submission.csv

echo.
echo 4. Validating Submission...
python validate_submission.py output/submission.csv

echo.
echo ========================================================
echo DONE!
echo ========================================================
pause
