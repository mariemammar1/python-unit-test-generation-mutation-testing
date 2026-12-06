import json
from pathlib import Path
import sys
from unittest.mock import MagicMock, patch

import pytest
import requests

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from agent.test_improvement_agent import TestImprovementAgent
from llm.llm_client import LLMClient, OllamaTimeoutError
from orchestrator.pipeline_runner import PipelineRunner
from tools.test_generator import MAX_MUTANTS_IN_PROMPT, TestGenerator


def test_llm_client_uses_configurable_timeout_and_logs_duration(capsys, monkeypatch):
    monkeypatch.setenv("OLLAMA_TIMEOUT", "45")
    monkeypatch.setenv("OLLAMA_NUM_PREDICT", "512")
    client = LLMClient()
    assert client.timeout == 45.0
    assert client.num_predict == 512

    custom_client = LLMClient(timeout=12.5, num_predict=256)
    assert custom_client.timeout == 12.5
    assert custom_client.num_predict == 256

    fake_resp = MagicMock()
    fake_resp.status_code = 200
    fake_resp.ok = True
    fake_resp.json.return_value = {"response": "def test_ok():\n    assert True\n"}

    with patch("llm.llm_client.requests.post", return_value=fake_resp) as mock_post:
        output = custom_client.generate("small prompt")

    assert "def test_ok" in output
    assert mock_post.call_args.kwargs["timeout"] == 12.5
    assert mock_post.call_args.kwargs["json"]["options"]["num_predict"] == 256

    captured = capsys.readouterr().out
    assert "prompt_chars=12" in captured
    assert "Ollama responded in" in captured


def test_llm_client_raises_ollama_timeout_error_with_context():
    client = LLMClient(timeout=5.0)

    with patch(
        "llm.llm_client.requests.post",
        side_effect=requests.exceptions.ReadTimeout("Read timed out"),
    ):
        with pytest.raises(OllamaTimeoutError) as exc_info:
            client.generate("some improvement prompt")

    assert "timed out" in str(exc_info.value)
    assert "timeout=5s" in str(exc_info.value)
    assert "prompt_chars=23" in str(exc_info.value)


def test_improvement_prompt_caps_mutants_and_logs_context_size(capsys):
    llm = MagicMock()
    llm.generate.return_value = "def test_extra():\n    assert True\n"
    generator = TestGenerator(llm)
    agent = TestImprovementAgent()

    analyses = [
        {
            "mutant_id": f"subject.date_utils.m_{i}",
            "original": f"if x > {i}:",
            "mutated": f"if x >= {i}:",
            "suggested_strategy": "boundary_value_test",
        }
        for i in range(15)
    ]
    instructions = agent.generate_improvement_instructions(analyses)
    source_code = "def check(x):\n    return x > 0\n"

    generator.generate_improved_tests(
        source_code,
        instructions,
        module_name="subject.date_utils",
    )

    sent_prompt = llm.generate.call_args[0][0]
    assert f"and {15 - MAX_MUTANTS_IN_PROMPT} more surviving mutants" in sent_prompt
    assert "original: if x > 0:" in sent_prompt
    assert "mutated:  if x >= 0:" in sent_prompt

    captured = capsys.readouterr().out
    assert "mutants_total=15" in captured
    assert f"mutants_in_prompt={MAX_MUTANTS_IN_PROMPT}" in captured
    assert "prompt_chars=" in captured


def _setup_runner(tmp_path: Path, max_iterations: int = 3) -> PipelineRunner:
    src_dir = tmp_path / "src" / "subject"
    tests_dir = tmp_path / "tests"
    reports_dir = tmp_path / "reports"
    src_dir.mkdir(parents=True)
    tests_dir.mkdir(parents=True)
    reports_dir.mkdir(parents=True)

    source_file = src_dir / "calculator.py"
    source_file.write_text("def is_positive(x):\n    return x > 0\n", encoding="utf-8")
    test_file = tests_dir / "test_calculator_ai.py"
    report_file = reports_dir / "final_report.json"

    return PipelineRunner(
        max_iterations=max_iterations,
        project_dir=tmp_path,
        source_file=source_file,
        generated_test_file=test_file,
        report_file=report_file,
        module_name="subject.calculator",
        llm_timeout=2.0,
    )


def test_react_loop_stops_immediately_on_timeout_and_records_failure_in_report(tmp_path):
    runner = _setup_runner(tmp_path, max_iterations=3)
    runner.generated_test_file.write_text(
        "from subject.calculator import is_positive\ndef test_pos():\n    assert is_positive(5)\n",
        encoding="utf-8",
    )

    runner.mutation_tool.run_mutation_testing = MagicMock(
        return_value={
            "success": True,
            "killed": 1,
            "survived": 1,
            "total": 2,
            "surviving_mutants": [
                {
                    "id": "subject.calculator.x_is_positive__mutmut_2",
                    "original": "return x > 0",
                    "mutated": "return x > 1",
                }
            ],
            "output": "2/2",
        }
    )

    with patch(
        "llm.llm_client.requests.post",
        side_effect=requests.exceptions.ReadTimeout("Read timed out"),
    ) as mock_post:
        with pytest.raises(OllamaTimeoutError) as exc_info:
            runner.mutation_testing({"coverage_measurement": {"coverage": 100.0}})

    # Must not retry indefinitely after timeout
    assert mock_post.call_count == 1
    assert "ReAct Test Improvement timed out at iteration 1" in str(exc_info.value)

    saved_report = json.loads(runner.report_file.read_text(encoding="utf-8"))
    assert saved_report["initial"]["coverage"] == 100.0
    assert saved_report["initial"]["mutation_score"] == 50.0
    assert saved_report["summary"]["status"] == "failed"
    assert saved_report["summary"]["failed_stage"] == "test_improvement"
    assert saved_report["summary"]["failed_iteration"] == 1
    assert "timed out" in saved_report["summary"]["error"]


def test_react_loop_completes_successfully_with_realistic_improvement(tmp_path):
    runner = _setup_runner(tmp_path, max_iterations=2)
    runner.generated_test_file.write_text(
        "from subject.calculator import is_positive\ndef test_pos():\n    assert is_positive(5)\n",
        encoding="utf-8",
    )

    runner.mutation_tool.run_mutation_testing = MagicMock(
        side_effect=[
            {
                "success": True,
                "killed": 1,
                "survived": 1,
                "total": 2,
                "surviving_mutants": [
                    {
                        "id": "subject.calculator.x_is_positive__mutmut_2",
                        "original": "return x > 0",
                        "mutated": "return x > 1",
                    }
                ],
                "output": "2/2",
            },
            {
                "success": True,
                "killed": 2,
                "survived": 0,
                "total": 2,
                "surviving_mutants": [],
                "output": "2/2",
            },
        ]
    )

    runner.test_generator.llm_client.generate = MagicMock(
        return_value=(
            "from subject.calculator import is_positive\n\n"
            "def test_is_positive_boundary_one():\n"
            "    assert is_positive(1) is True\n"
        )
    )

    result = runner.mutation_testing({"coverage_measurement": {"coverage": 100.0}})
    report = runner.final_report({})

    assert result["iterations"] == 1
    assert report["final"]["mutation_score"] == 100.0
    assert report["summary"]["all_mutants_killed"] is True
    assert "status" not in report["summary"]
