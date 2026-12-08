from pathlib import Path
from project.project_analyzer import ProjectAnalyzer

project_dir = Path(
    r"D:\projet_test\sample_python_project"
)

analyzer = ProjectAnalyzer()

modules = analyzer.analyze(project_dir)

print("\nModules Python détectés :")

for module in modules:
    print(
        f"- {module.relative_path} | "
        f"{module.module_name}"
    )

print(f"\nTotal : {len(modules)} modules")