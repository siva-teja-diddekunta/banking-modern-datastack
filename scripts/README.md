# Git Automation Scripts

This directory contains automation scripts for managing git operations in the Banking Modern Data Stack project.

## Git Push Automation

The `git_push_automation.py` script automates the process of staging, committing, and pushing data to git with retry logic for network failures.

### Features

- **Automatic staging**: Stages all changes or specific files
- **Auto-generated commit messages**: Creates timestamps commit messages or use custom ones
- **Retry logic**: Automatically retries failed pushes with exponential backoff (2s, 4s, 8s, 16s)
- **Branch validation**: Ensures proper branch naming conventions
- **Status checking**: Reports on current git status and changes

### Usage

#### Basic Usage

```bash
# Push all changes with auto-generated commit message
python scripts/git_push_automation.py

# Push with custom commit message
python scripts/git_push_automation.py -m "Add new banking features"

# Push to specific branch
python scripts/git_push_automation.py -b claude/my-feature-branch

# Push specific files only
python scripts/git_push_automation.py -f docker/dags/banking_etl.py banking_dbt/models/staging/stg_transactions.sql
```

#### Advanced Usage

```bash
# Fetch from remote before pushing
python scripts/git_push_automation.py --fetch -m "Update data models"

# Combine multiple options
python scripts/git_push_automation.py \
  --fetch \
  -b claude/push-data-to-git-011CUp7bQhJQTa4n8Yic2G5p \
  -m "Complete banking data stack implementation" \
  -f docker/dags/*.py banking_dbt/models/**/*.sql
```

### Command Line Arguments

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `--message` | `-m` | Custom commit message | Auto-generated with timestamp |
| `--branch` | `-b` | Branch to push to | Current branch |
| `--files` | `-f` | Specific files to stage | All changes |
| `--fetch` | | Fetch from remote before pushing | False |

### Retry Logic

The script implements exponential backoff for network failures:

1. **Attempt 1**: Immediate push
2. **Attempt 2**: Wait 2 seconds, retry
3. **Attempt 3**: Wait 4 seconds, retry
4. **Attempt 4**: Wait 8 seconds, retry
5. **Attempt 5**: Wait 16 seconds, final retry

The script will fail fast on permission errors (403) without retrying.

### Branch Naming Convention

For successful pushes, branch names should:
- Start with `claude/`
- End with the session ID

Example: `claude/push-data-to-git-011CUp7bQhJQTa4n8Yic2G5p`

### Exit Codes

- `0`: Success
- `1`: Failure (check error messages for details)

### Examples

#### Example 1: Quick commit and push
```bash
python scripts/git_push_automation.py -m "Add transaction analytics"
```

Output:
```
============================================================
Git Push Automation - Banking Modern Data Stack
============================================================

1. Checking git status...
   Found 5 file(s) with changes:
   - M docker/dags/banking_etl_pipeline.py
   - A banking_dbt/models/marts/fct_daily_transactions.sql
   ...

2. Staging files...
✓ Successfully staged files

3. Creating commit...
✓ Successfully created commit: Add transaction analytics

4. Pushing to remote...
Attempt 1/4: Pushing to origin/claude/push-data-to-git-011CUp7bQhJQTa4n8Yic2G5p...
✓ Successfully pushed to origin/claude/push-data-to-git-011CUp7bQhJQTa4n8Yic2G5p

============================================================
✓ Successfully completed git push workflow!
============================================================
```

#### Example 2: Push with retry on network failure
```bash
python scripts/git_push_automation.py -m "Update DBT models"
```

Output showing retry:
```
...
4. Pushing to remote...
Attempt 1/4: Pushing to origin/main...
⚠ Push failed. Retrying in 2 seconds...
  Error: Connection timeout

Attempt 2/4: Pushing to origin/main...
✓ Successfully pushed to origin/main
...
```

### Integration with CI/CD

You can integrate this script into your CI/CD pipeline:

```yaml
# .github/workflows/auto-push.yml
name: Auto Push Data

on:
  schedule:
    - cron: '0 */6 * * *'  # Every 6 hours

jobs:
  push-data:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: Push data to git
        run: python scripts/git_push_automation.py -m "Automated data update"
```

## Troubleshooting

### Permission Denied (403)

If you get a 403 error, check:
1. Branch name follows the convention (claude/...)
2. You have push permissions to the repository
3. Remote URL is correct

### No Changes to Commit

If you see "No changes to commit", it means:
- Working directory is clean
- All changes are already committed
- Files might be in .gitignore

### Push Fails After All Retries

If push fails after 4 retries:
1. Check internet connection
2. Verify remote repository is accessible
3. Check if remote branch exists
4. Try manually: `git push -u origin <branch-name>`
