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


@pytest.mark.parametrize("value", [[], None, False, ""])
def test_servers_reject_non_object_params(value):
    params = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": value})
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


@pytest.fixture(params=[MCPServer, PrimitiveMCP])
def dispatch(request):
    server = request.param()
    server.is_initialized = True
    server.register_tool("echo", "", {}, lambda: "ok")

    def send(**fields):
        raw = json.dumps({"jsonrpc": "2.0", **fields})
        if isinstance(server, MCPServer):
            response = server.handle_message(raw)
            return json.loads(response) if response else None
        sent = []
        server.send_message = sent.append
        server._handle_raw_message(raw)
        assert len(sent) <= 1
        return sent[0] if sent else None

    return send


@pytest.mark.parametrize("params", [{"name": []}, {"name": "echo", "arguments": []}])
def test_invalid_tool_params(dispatch, params):
    response = dispatch(id=0, method="tools/call", params=params)
    assert response["id"] == 0
    assert response["error"]["code"] == INVALID_PARAMS


def test_invalid_resource_uri_does_not_stop_stdio(monkeypatch):
    server = PrimitiveMCP()
    server.is_initialized = True
    sent = []
    server.send_message = sent.append
    payload = (
        '{"jsonrpc":"2.0","id":1,"method":"resources/read","params":{"uri":{}}}\n'
        '{"jsonrpc":"2.0","id":2,"method":"ping"}\n'
    )
    monkeypatch.setattr(sys, "stdin", io.StringIO(payload))
    server.run()
    assert sent[0]["error"]["code"] == INVALID_PARAMS
    assert sent[1]["id"] == 2 and sent[1]["result"] == {}


def test_invalid_request_fields(dispatch):
    assert dispatch(id=1, method=42)["error"]["code"] == INVALID_REQUEST
    response = dispatch(id=True, method="ping")
    assert response["id"] is None and response["error"]["code"] == INVALID_REQUEST


def test_notification_and_explicit_null_id(dispatch):
    assert dispatch(method="ping", params=[]) is None
    assert dispatch(id=None, method="ping") == {"jsonrpc": "2.0", "id": None, "result": {}}
