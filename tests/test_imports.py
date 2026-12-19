import json
import subprocess
import sys


def test_package_exports_server_classes():
    import src

    assert src.MCPServer.__name__ == "MCPServer"
    assert src.PrimitiveMCP.__name__ == "PrimitiveMCP"


def test_simulation_script_still_runs():
    result = subprocess.run(
        [sys.executable, "src/simulation.py"],
        capture_output=True,
        text=True,
        check=True,
    )
    responses = [
        json.loads(line.split(" -> ", 1)[1])
        for line in result.stdout.splitlines()
        if "[SUNUCUDAN CEVAP] ->" in line
    ]
    assert len(responses) == 3
    assert responses[0]["result"]["serverInfo"]["name"] == "mcp-simple-server"
    assert responses[2]["result"]["isError"] is True
