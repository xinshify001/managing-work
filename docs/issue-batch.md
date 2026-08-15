# GitHub Issues Batch

This repository includes a small Python utility for creating or updating GitHub issues from a structured file.

## Usage

```bash
python issue_batch.py --repo owner/repo --input examples/issues.csv --dry-run
```

The script accepts CSV, TSV, and JSON inputs. Each row represents one issue.

### CSV example

```csv
title,body,labels,assignees,number
"Alpha issue","Example body","bug,triage","octocat",
"Update issue","Body update","","","42"
```

- `number` is optional.
- If it is present, the tool updates the existing issue instead of creating a new one.
- `labels` and `assignees` are comma-separated values.

## Dry run

Dry run mode prints the final `gh issue` commands without executing them.

## Validation

```bash
python -m unittest discover -s tests -v
```
