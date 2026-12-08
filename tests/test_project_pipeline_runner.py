from typing import ClassVar

from project.project_pipeline_runner import ProjectPipelineRunner


class FakeModule:
    def __init__(self, file_path, relative_path, module_name):
        self.file_path = file_path
        self.relative_path = relative_path
        self.module_name = module_name


class FakeAnalyzer:
    def analyze(self, project_dir):
        return [
            FakeModule(
                project_dir / "app.py",
                "app.py",
                "app",
            ),
            FakeModule(
                project_dir / "services" / "user.py",
                "services/user.py",
                "services.user",
            ),
        ]


class FakePipelineRunner:
    calls: ClassVar[list[str]] = []

    def __init__(
        self,
        source_file,
        generated_test_file,
        report_file,
        project_dir,
        module_name,
        isolate_mutation_testing=False,
    ):
        self.source_file = source_file
        self.generated_test_file = generated_test_file
        self.report_file = report_file
        self.project_dir = project_dir
        self.module_name = module_name
        self.isolate_mutation_testing = isolate_mutation_testing
        self.pytest_tool = FakePytestTool()
        self.coverage_tool = FakeCoverageTool()

        FakePipelineRunner.calls.append(module_name)

    def run(self):
        return {
            "module": self.module_name,
            "status": "completed",
        }


class FakePytestTool:
    def run_tests(self, test_file, cwd=None):
        return {
            "success": True,
            "passed": 1,
            "failed": 0,
            "errors": 0,
        }


class FakeCoverageTool:
    def measure_coverage(self, source_file, test_file, cwd=None):
        return {
            "success": True,
            "coverage": 100.0,
            "covered_statements": 1,
            "total_statements": 1,
        }


def test_pipeline_runs_for_every_module(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "project.project_pipeline_runner.ProjectAnalyzer",
        FakeAnalyzer,
    )

    FakePipelineRunner.calls = []

    runner = ProjectPipelineRunner(
        project_dir=tmp_path,
        runner_factory=FakePipelineRunner,
    )

    result = runner.run()

    assert result["total_modules"] == 2
    assert result["successful_modules"] == 2
    assert result["failed_modules"] == 0

    assert FakePipelineRunner.calls == [
        "app",
        "services.user",
    ]
    assert result["module_results"][0]["pytest_verification"]["passed"] == 1


def test_pipeline_uses_specific_paths_for_each_module(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(
        "project.project_pipeline_runner.ProjectAnalyzer",
        FakeAnalyzer,
    )

    created_runners = []

    class RecordingRunner(FakePipelineRunner):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            created_runners.append(self)

    runner = ProjectPipelineRunner(
        project_dir=tmp_path,
        runner_factory=RecordingRunner,
    )

    runner.run()

    assert len(created_runners) == 2

    assert created_runners[0].source_file.name == "app.py"

    assert (
        created_runners[0].generated_test_file.name
        == "test_app_ai.py"
    )

    assert created_runners[1].source_file.name == "user.py"

    assert (
        created_runners[1].generated_test_file.name
        == "test_user_ai.py"
    )
    assert all(
        runner.isolate_mutation_testing
        for runner in created_runners
    )


def test_pipeline_continues_after_module_failure(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(
        "project.project_pipeline_runner.ProjectAnalyzer",
        FakeAnalyzer,
    )

    class FailingRunner(FakePipelineRunner):
        def run(self):
            if self.module_name == "app":
                raise RuntimeError("Pipeline error")

            return {
                "module": self.module_name,
                "status": "completed",
            }

    runner = ProjectPipelineRunner(
        project_dir=tmp_path,
        runner_factory=FailingRunner,
    )

    result = runner.run()

    assert result["total_modules"] == 2
    assert result["successful_modules"] == 1
    assert result["failed_modules"] == 1

    assert result["module_results"][0]["status"] == "failed"
    assert result["module_results"][1]["status"] == "success"


def test_pipeline_continues_after_runner_construction_failure(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(
        "project.project_pipeline_runner.ProjectAnalyzer",
        FakeAnalyzer,
    )
    created_runners = []

    def runner_factory(**kwargs):
        if kwargs["module_name"] == "app":
            raise RuntimeError("Runner construction error")
        runner = FakePipelineRunner(**kwargs)
        created_runners.append(runner)
        return runner

    result = ProjectPipelineRunner(
        project_dir=tmp_path,
        runner_factory=runner_factory,
    ).run()

    assert result["successful_modules"] == 1
    assert result["failed_modules"] == 1
    assert result["module_results"][0]["module"] == "app"
    assert result["module_results"][0]["source_file"] == "app.py"
    assert result["module_results"][0]["status"] == "failed"
    assert result["module_results"][0]["error"] == "Runner construction error"
    assert result["module_results"][1]["module"] == "services.user"
    assert result["module_results"][1]["status"] == "success"
    assert len(created_runners) == 1


def test_invalid_project_path_raises_error(tmp_path):
    runner = ProjectPipelineRunner(
        project_dir=tmp_path / "missing_project",
        runner_factory=FakePipelineRunner,
    )

    try:
        runner.run()
    except FileNotFoundError:
        pass
    else:
        assert False, "Expected FileNotFoundError"
def test_modules_with_same_name_have_different_output_paths(
    tmp_path,
    monkeypatch,
):
    class DuplicateNameAnalyzer:
        def analyze(self, project_dir):
            return [
                FakeModule(
                    project_dir / "services" / "user.py",
                    "services/user.py",
                    "services.user",
                ),
                FakeModule(
                    project_dir / "controllers" / "user.py",
                    "controllers/user.py",
                    "controllers.user",
                ),
            ]

    monkeypatch.setattr(
        "project.project_pipeline_runner.ProjectAnalyzer",
        DuplicateNameAnalyzer,
    )

    created_runners = []

    class RecordingRunner(FakePipelineRunner):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            created_runners.append(self)

    runner = ProjectPipelineRunner(
        project_dir=tmp_path,
        runner_factory=RecordingRunner,
    )

    runner.run()

    assert len(created_runners) == 2

    assert (
        created_runners[0].generated_test_file
        != created_runners[1].generated_test_file
    )

    assert (
        created_runners[0].report_file
        != created_runners[1].report_file
    )