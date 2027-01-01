from types import SimpleNamespace
from unittest import mock

from tornado.websocket import WebSocketClosedError

from jupyter_server_proxy import handlers


def _fake_handler():
    handler = mock.Mock()
    handler._check_host_allowlist.return_value = True
    handler.unix_socket = None
    handler.get_client_uri.return_value = "ws://localhost:8080/"
    handler.proxy_request_headers.return_value = {}
    handler._requested_subprotocols = None
    handler.selected_subprotocol = None
    return handler


async def test_backend_message_after_client_closed(monkeypatch):
    callbacks = {}

    async def fake_connect(request, on_message_callback, **kwargs):
        callbacks["message"] = on_message_callback
        return mock.Mock(selected_subprotocol=None)

    monkeypatch.setattr(handlers, "pingable_ws_connect", fake_connect)
    handler = _fake_handler()
    await handlers.ProxyHandler.proxy_open(handler, "localhost", 8080, "/")

    handler.write_message.side_effect = WebSocketClosedError()
    callbacks["message"]("goodbye")
    handler.close.assert_called_once_with()


def test_client_message_after_backend_closed():
    handler = _fake_handler()
    handler.ws.write_message.side_effect = WebSocketClosedError()
    handlers.ProxyHandler.on_message(handler, "hello")
    handler.close.assert_called_once_with()


def test_port_probe_falls_back_to_loopback():
    """Free-port discovery retries on loopback when wildcard bind is denied."""
    handler = SimpleNamespace(
        requested_unix_socket=False,
        requested_port=0,
        state={},
    )
    sock = mock.MagicMock()
    sock.__enter__.return_value = sock
    sock.bind.side_effect = [PermissionError(1, "Operation not permitted"), None]
    sock.getsockname.return_value = ("127.0.0.1", 12345)

    with mock.patch.object(handlers.socket, "socket", return_value=sock):
        port = handlers.SuperviseAndProxyHandler.port.fget(handler)

    assert port == 12345
    assert sock.bind.call_args_list == [
        mock.call(("", 0)),
        mock.call(("127.0.0.1", 0)),
    ]
