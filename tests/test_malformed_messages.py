import io
import json
import sys

import pytest

from src.PrimitiveMCP import PrimitiveMCP
from src.protocol import INVALID_PARAMS, INVALID_REQUEST
from src.server import MCPServer

BAD_JSON = ["[]", "null", "42", '"hello"']


@pytest.mark.parametrize("payload", BAD_JSON)
def test_server_rejects_non_object_json(payload):
    response = json.loads(MCPServer().handle_message(payload))
    assert response["id"] is None and response["error"]["code"] == INVALID_REQUEST


@pytest.mark.parametrize("payload", BAD_JSON)
def test_primitive_mcp_rejects_non_object_json(payload):
    server = PrimitiveMCP()
    sent = []
    server.send_message = sent.append
    server._handle_raw_message(payload)
    assert sent[0]["id"] is None and sent[0]["error"]["code"] == INVALID_REQUEST


def test_servers_reject_non_object_params():
    params = '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":[]}'
    response = json.loads(MCPServer().handle_message(params))
    assert response["error"]["code"] == INVALID_PARAMS
    server = PrimitiveMCP()
    sent = []
    server.send_message = sent.append
    server._handle_raw_message(params)
    assert sent[0]["error"]["code"] == INVALID_PARAMS


def test_primitive_mcp_survives_malformed_line(monkeypatch):
    server = PrimitiveMCP()
    sent = []
    server.send_message = sent.append
    payload = '[]\n{"jsonrpc":"2.0","id":1,"method":"initialize"}\n'
    monkeypatch.setattr(sys, "stdin", io.StringIO(payload))
    server.run()
    assert sent[0]["error"]["code"] == INVALID_REQUEST
    assert sent[1]["id"] == 1 and "result" in sent[1]
