(examples)=

# Examples

If you are looking for examples on how to configure `jupyter-server-proxy`, you might want to check existing
projects on GitHub, such as:

- [jupyter-pgweb-proxy](https://github.com/illumidesk/jupyter-pgweb-proxy): Run [pgweb](https://github.com/sosedoff/pgweb) (cross-platform PostgreSQL client)
- [jupyter-pluto-proxy](https://github.com/illumidesk/jupyter-pluto-proxy): Run [Pluto.jl](https://github.com/fonsp/Pluto.jl) (notebooks for Julia)
- [jupyterserverproxy-openrefine](https://github.com/psychemedia/jupyterserverproxy-openrefine): Run [OpenRefine](https://openrefine.org/) (tool for working with messy data)
- [gator](https://github.com/mamba-org/gator): Run the Mamba Navigator (JupyterLab-based standalone application)
- [selkies](https://github.com/selkies-project/selkies): Run a Linux desktop over a Unix socket, in a browser tab of its own (low-latency remote desktop streaming with audio and GPU encoding)

Projects can also add the `jupyter-server-proxy` topic to the GitHub repository to make it more discoverable:
[https://github.com/topics/jupyter-server-proxy](https://github.com/topics/jupyter-server-proxy)

## Add a response header to a proxied service

Use a named service's `rewrite_response` hook to change an HTTP response
without modifying the application. For example, to prevent a browser from
caching a preview of a changing report, add the following to
`jupyter_server_config.py`:

```python
import sys


def disable_preview_cache(response):
    response.headers["Cache-Control"] = "no-store"


c.ServerProxy.servers = {
    "report-preview": {
        "command": [sys.executable, "-m", "http.server", "{port}", "--bind", "127.0.0.1"],
        "rewrite_response": disable_preview_cache,
    },
}
```

Start Jupyter in a directory containing only the files you want to preview.
Open `report-preview/` relative to your Jupyter server's base URL. In the
browser's Network panel, inspect a report file: its response should have
`Cache-Control: no-store`, with its contents and status unchanged.
If you already configure other services, add the `report-preview` entry to
your existing `servers` dictionary instead of replacing it.

Name the callback argument `response` and modify it in place; its return
value is ignored. This hook works on buffered HTTP responses, not on
WebSocket traffic or raw-socket proxies.
