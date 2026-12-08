from pathlib import Path

from project.project_pipeline_runner import ProjectPipelineRunner


class FakePipelineRunner:
    def __init__(
        self,
        source_file,
        generated_test_file,
        report_file,
        project_dir,
        module_name,
    ):
        self.source_file = source_file
        self.generated_test_file = generated_test_file
        self.report_file = report_file
        self.project_dir = project_dir
        self.module_name = module_name

    def run(self):
        print(f"\n[FAKE PIPELINE] Module : {self.module_name}")
        print(f"  Source : {self.source_file}")
        print(f"  Test généré : {self.generated_test_file}")
        print(f"  Rapport : {self.report_file}")

        return {
            "module": self.module_name,
            "status": "simulated",
        }


if __name__ == "__main__":
    project_dir = Path(
        r"D:\projet_test\sample_python_project"
    )

    runner = ProjectPipelineRunner(
        project_dir=project_dir,
        runner_factory=FakePipelineRunner,
    )

    result = runner.run()

    print("\n========== PROJECT PIPELINE SUMMARY ==========")
    print(f"Total modules : {result['total_modules']}")
    print(f"Successful : {result['successful_modules']}")
    print(f"Failed : {result['failed_modules']}")