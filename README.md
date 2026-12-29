# Task 1: Testing

## Architecture
- workflow.py: CSV validation, risk-level enforcement, state machine (draft->approved->sent->logged), token/cost estimation
- test_workflow.py: unit tests for CSV validation, risk level, state machine
- prospects10.csv: 10 prospects sample
- run_summary.csv: run output with time, tokens, cost, drafts, approvals

## Safety Rules
- Invalid CSV / invalid email blocked
- High risk (injection words) auto rejected, medium/high needs approval
- Invalid state transitions blocked

## Run Instructions
pip install coverage
python workflow.py
coverage run -m unittest test_workflow -v
coverage report -m
coverage html