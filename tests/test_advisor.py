import io
import json
import os
import sys
import unittest
import urllib.error
from unittest.mock import Mock, patch

import ask_advisor as cli


class AdvisorTests(unittest.TestCase):
    @patch.object(cli, "request_json")
    def test_deepseek(self, request):
        request.return_value = {"choices": [{"message": {"content": "answer"}}]}
        self.assertEqual(cli.ask("deepseek", "public", "model"), "answer")
        payload = json.loads(request.call_args.args[0].data)
        self.assertEqual(payload["messages"][-1]["content"], "public")

    @patch.object(cli, "request_json")
    def test_gemini_filters_non_output(self, request):
        request.return_value = {"steps": [
            {"type": "other", "content": [{"type": "text", "text": "hidden"}]},
            {"type": "model_output", "content": [{"type": "text", "text": "answer"}]}]}
        self.assertEqual(cli.ask("gemini", "public", "model"), "answer")
        request.return_value = {"metadata": "hidden"}
        with self.assertRaises(cli.AdvisorError):
            cli.ask("gemini", "public", "model")

    @patch.object(cli, "ask")
    def test_fallback(self, ask):
        ask.side_effect = [cli.AdvisorError(503, "busy"), "answer"]
        self.assertEqual(cli.run_question("gemini", "q", None, "s", 5), "answer")
        self.assertEqual([call.args[2] for call in ask.call_args_list], cli.GEMINI_FALLBACKS[:2])

    @patch.object(cli, "ask")
    def test_no_retry_on_auth_or_pinned_model(self, ask):
        for code, model in [(401, None), (429, "pinned")]:
            ask.reset_mock()
            ask.side_effect = cli.AdvisorError(code, "failed")
            with self.assertRaises(cli.AdvisorError):
                cli.run_question("gemini", "q", model, "s", 5)
            ask.assert_called_once()

    @patch.dict(os.environ, {"CODEX_SSH_TARGET": "advisor"})
    @patch.object(cli.subprocess, "run")
    def test_ssh(self, run):
        run.return_value = Mock(returncode=0, stdout="answer")
        self.assertEqual(cli.ask_codex("sample question"), "answer")
        self.assertNotIn("sample question", str(run.call_args.args))
        self.assertIn("sample question", run.call_args.kwargs["input"])
        os.environ["CODEX_SSH_TARGET"] = "-invalid"
        with self.assertRaises(cli.AdvisorError):
            cli.ask_codex("q")
        run.assert_called_once()

    @patch.dict(sys.modules, {"dynamic_credentials": Mock()})
    @patch.object(cli.urllib.request, "build_opener")
    def test_http_error_redaction(self, opener):
        opener.return_value.open.side_effect = urllib.error.HTTPError(
            "url", 403, "hidden", {}, io.BytesIO(b"hidden"))
        with self.assertRaises(cli.AdvisorError) as result:
            cli.deepseek_balance()
        self.assertNotIn("hidden", str(result.exception))
        self.assertEqual(result.exception.code, 403)

    @patch.object(sys, "argv", ["cli", "gemini", "--test"])
    @patch.object(sys, "stdout", new_callable=io.StringIO)
    @patch.object(cli, "run_question", side_effect=ValueError("hidden"))
    def test_probe_failure(self, run, output):
        with self.assertRaises(SystemExit) as result:
            cli.main()
        self.assertEqual(result.exception.code, 1)
        self.assertFalse(json.loads(output.getvalue())["ok"])
        self.assertNotIn("hidden", output.getvalue())
