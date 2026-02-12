"""Plain-text prompt building blocks for workflows."""

from skills.lib.workflow.prompts.subagent import (
    task_tool_instruction,
    sub_agent_invoke,
    parallel_constraint,
    subagent_dispatch,
    template_dispatch,
    roster_dispatch,
)
from skills.lib.workflow.prompts.step import format_step
from skills.lib.workflow.prompts.file import format_file_content

__all__ = [
    "task_tool_instruction",
    "sub_agent_invoke",
    "parallel_constraint",
    "subagent_dispatch",
    "template_dispatch",
    "roster_dispatch",
    "format_step",
    "format_file_content",
]
