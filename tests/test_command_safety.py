"""
Tests for the destructive command check
"""
import pytest

from app.core.command_safety import find_prohibited_command
from app.services.sandbox import SandboxRunner


@pytest.mark.parametrize("script", [
    "rm -rf /important/data",
    "rm -f -r data",
    "rm data --recursive",
    "/bin/rm -Rf data",
    "cat a.csv && rm -rf data",
    "ls | xargs rm -rf",
    'bash -c "rm -rf data"',
    "if true; then rm -r data; fi",
    "rm \\\n  -rf data",
    "find data -name '*.csv' -delete",
    "sudo cat a.csv",
    "echo done; shutdown now",
    "mkfs.ext4 /dev/sda",
])
def test_blocks_destructive_commands(script):
    assert find_prohibited_command(script) is not None


@pytest.mark.parametrize("script", [
    "cat sales.csv",
    "rm -f tmp/clean.csv",
    'rm "$TEMP_FILE"',
    "# rm -rf is not used here\ncat sales.csv",
    "awk -F',' '{print $1}' sales.csv > /tmp/out.csv",
    "sort -r sales.csv",
    "rm report-r.csv",
    "grep add sales.csv",
])
def test_allows_normal_commands(script):
    assert find_prohibited_command(script) is None


def test_sandbox_refuses_to_execute(tmp_path):
    """A blocked script must not run at all, not even its first line"""
    marker = tmp_path / "marker.txt"
    script = tmp_path / "step_1.sh"
    script.write_text(f'#!/bin/bash\ntouch "{marker}"\nrm -rf "{tmp_path}/nothing"\n')

    result = SandboxRunner(sandbox_base_path=str(tmp_path / "sandbox"))._execute_bash_step(
        str(script), str(tmp_path)
    )

    assert result["exit_code"] == 126
    assert "prohibited" in result["stderr"]
    assert not marker.exists()
