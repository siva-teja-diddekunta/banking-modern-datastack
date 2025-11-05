#!/usr/bin/env python3
"""
Git Automation Script for Banking Modern Data Stack
This script automates the process of staging, committing, and pushing data to git.
"""

import subprocess
import sys
import argparse
from datetime import datetime
from pathlib import Path
import time


class GitAutomation:
    """Handles automated git operations with retry logic."""

    def __init__(self, repo_path: str = ".", branch: str = None):
        self.repo_path = Path(repo_path)
        self.branch = branch
        self.max_retries = 4

    def run_command(self, command: list, check: bool = True) -> tuple:
        """Execute a shell command and return output."""
        try:
            result = subprocess.run(
                command,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=check
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.CalledProcessError as e:
            return e.returncode, e.stdout, e.stderr

    def get_current_branch(self) -> str:
        """Get the current git branch name."""
        returncode, stdout, _ = self.run_command(["git", "branch", "--show-current"])
        if returncode == 0:
            return stdout.strip()
        return None

    def check_git_status(self) -> dict:
        """Check git status and return information about changes."""
        returncode, stdout, _ = self.run_command(["git", "status", "--porcelain"])

        if returncode != 0:
            return {"has_changes": False, "files": []}

        files = [line.strip() for line in stdout.split('\n') if line.strip()]
        return {
            "has_changes": len(files) > 0,
            "files": files,
            "count": len(files)
        }

    def stage_files(self, files: list = None) -> bool:
        """Stage files for commit. If files is None, stage all changes."""
        if files is None:
            command = ["git", "add", "."]
        else:
            command = ["git", "add"] + files

        returncode, stdout, stderr = self.run_command(command, check=False)

        if returncode == 0:
            print(f"✓ Successfully staged files")
            return True
        else:
            print(f"✗ Failed to stage files: {stderr}")
            return False

    def create_commit(self, message: str = None) -> bool:
        """Create a git commit with the provided message."""
        if message is None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message = f"Auto-commit: Update data stack - {timestamp}"

        returncode, stdout, stderr = self.run_command(
            ["git", "commit", "-m", message],
            check=False
        )

        if returncode == 0:
            print(f"✓ Successfully created commit: {message}")
            return True
        else:
            if "nothing to commit" in stderr or "nothing to commit" in stdout:
                print("ℹ No changes to commit")
                return True
            print(f"✗ Failed to create commit: {stderr}")
            return False

    def push_with_retry(self, branch: str = None) -> bool:
        """Push to remote with exponential backoff retry logic."""
        if branch is None:
            branch = self.branch or self.get_current_branch()

        if not branch:
            print("✗ No branch specified and could not determine current branch")
            return False

        retry_delays = [2, 4, 8, 16]  # Exponential backoff delays in seconds

        for attempt in range(self.max_retries):
            print(f"\nAttempt {attempt + 1}/{self.max_retries}: Pushing to origin/{branch}...")

            returncode, stdout, stderr = self.run_command(
                ["git", "push", "-u", "origin", branch],
                check=False
            )

            if returncode == 0:
                print(f"✓ Successfully pushed to origin/{branch}")
                return True

            # Check if it's a network error or permission error
            error_msg = stderr + stdout

            if "403" in error_msg or "forbidden" in error_msg.lower():
                print(f"✗ Permission denied (403). Branch might not follow naming convention.")
                print(f"  Branch should start with 'claude/' and end with session ID")
                return False

            if attempt < self.max_retries - 1:
                delay = retry_delays[attempt]
                print(f"⚠ Push failed. Retrying in {delay} seconds...")
                print(f"  Error: {stderr}")
                time.sleep(delay)
            else:
                print(f"✗ Failed to push after {self.max_retries} attempts")
                print(f"  Final error: {stderr}")
                return False

        return False

    def fetch_with_retry(self, branch: str = None) -> bool:
        """Fetch from remote with retry logic."""
        retry_delays = [2, 4, 8, 16]

        command = ["git", "fetch", "origin"]
        if branch:
            command.append(branch)

        for attempt in range(self.max_retries):
            print(f"\nAttempt {attempt + 1}/{self.max_retries}: Fetching from origin...")

            returncode, stdout, stderr = self.run_command(command, check=False)

            if returncode == 0:
                print(f"✓ Successfully fetched from origin")
                return True

            if attempt < self.max_retries - 1:
                delay = retry_delays[attempt]
                print(f"⚠ Fetch failed. Retrying in {delay} seconds...")
                time.sleep(delay)
            else:
                print(f"✗ Failed to fetch after {self.max_retries} attempts")
                return False

        return False

    def full_push_workflow(self, commit_message: str = None, files: list = None) -> bool:
        """Execute the full workflow: stage, commit, and push."""
        print("=" * 60)
        print("Git Push Automation - Banking Modern Data Stack")
        print("=" * 60)

        # Check status
        print("\n1. Checking git status...")
        status = self.check_git_status()

        if not status["has_changes"]:
            print("ℹ No changes detected. Nothing to push.")
            return True

        print(f"   Found {status['count']} file(s) with changes:")
        for file in status['files'][:10]:  # Show first 10 files
            print(f"   - {file}")
        if status['count'] > 10:
            print(f"   ... and {status['count'] - 10} more files")

        # Stage files
        print("\n2. Staging files...")
        if not self.stage_files(files):
            return False

        # Create commit
        print("\n3. Creating commit...")
        if not self.create_commit(commit_message):
            return False

        # Push to remote
        print("\n4. Pushing to remote...")
        if not self.push_with_retry():
            return False

        print("\n" + "=" * 60)
        print("✓ Successfully completed git push workflow!")
        print("=" * 60)
        return True


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Automate git operations for the banking data stack project"
    )
    parser.add_argument(
        "-m", "--message",
        help="Commit message (default: auto-generated with timestamp)",
        default=None
    )
    parser.add_argument(
        "-b", "--branch",
        help="Branch to push to (default: current branch)",
        default=None
    )
    parser.add_argument(
        "-f", "--files",
        nargs="+",
        help="Specific files to stage (default: all changes)",
        default=None
    )
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Fetch from remote before pushing"
    )

    args = parser.parse_args()

    git_auto = GitAutomation(branch=args.branch)

    if args.fetch:
        print("Fetching from remote...")
        git_auto.fetch_with_retry(args.branch)
        print()

    success = git_auto.full_push_workflow(
        commit_message=args.message,
        files=args.files
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
