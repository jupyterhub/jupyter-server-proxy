import os
import unittest
from unittest.mock import patch

from jupyter_theia_proxy import setup_theia


class TestWorkspace(unittest.TestCase):
    @patch("jupyter_theia_proxy.shutil.which", return_value="/bin/theia")
    def test_workspace_argument(self, _which):
        mounted = "/mnt/my notebooks"
        for configured, expected in [(None, "."), ("", "."), (mounted, mounted)]:
            env = {} if configured is None else {"JUPYTER_THEIA_WORKSPACE": configured}
            with self.subTest(workspace=configured):
                with patch.dict(os.environ, env, clear=True):
                    cwd = os.getcwd()
                    cmd = setup_theia()["command"](9999)
                    self.assertEqual(
                        cmd,
                        [
                            "theia",
                            "start",
                            expected,
                            "--hostname=127.0.0.1",
                            "--port=9999",
                        ],
                    )
                    self.assertEqual(os.getcwd(), cwd)
