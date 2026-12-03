# Halo AI placement guide
Halo AI turns a project idea into typed engineering artifacts. The Python CLI coordinates project analysis, architecture planning and decisions, technology selection and blueprint export. The Studio presents these workflow stages separately.
## Demonstration
Start with a constrained example such as an issue intake portal. Compare structured requirements against the plan, examine one alternative in the architecture decisions, then open the Markdown and JSON blueprint. Run the mocked tests to show how the validation path can be repeated.
## Run and verify
Use Python 3.12+ and follow `uv sync` in the [root README](../README.md). Start with `uv run halo version` and `uv run halo health`. For a targeted check, run `uv run pytest tests/test_config.py tests/test_planning.py tests/test_blueprint.py`. The audit passed 16 selected tests with mocked model responses. Live CLI inference requires a configured provider.
## Source and next steps
See the [planning validator](../app/planning/validator.py), [Python application](../app) and [Studio](../studio). Prepare one approved sample idea and its decision/blueprint output. Production work includes provider timeout and cost controls, tool-integration review and stronger model-output validation.
