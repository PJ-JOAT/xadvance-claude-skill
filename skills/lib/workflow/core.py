"""Data-driven workflow architecture.

Simplified Workflow/StepDef architecture for workflow introspection and
validation. The execution engine (Workflow.run()) was removed because skills
use CLI-based step invocation via format_output() functions.

What remains:
- StepDef: Step metadata (id, title, actions)
- Workflow: Collection of steps with validation
- Arg: Parameter metadata for CLI arguments
- Outcome: Step outcome enum (retained for module compatibility)
- StepContext: Runtime state container (retained for module compatibility)
"""

from __future__ import annotations

import inspect
from dataclasses import dataclass
from enum import Enum
from typing import Any


class Outcome(str, Enum):
    """Step outcome for transition graphs.

    Retained for backward compatibility with modules that define handler
    functions. The execution engine that dispatched on these outcomes was
    removed, but modules still import and reference them.
    """

    OK = "ok"
    FAIL = "fail"
    SKIP = "skip"
    ITERATE = "iterate"
    DEFAULT = "_default"


@dataclass
class StepContext:
    """Runtime state container passed to handlers.

    Retained for backward compatibility with modules that define handler
    functions. The execution engine was removed, but modules still import
    and reference StepContext in handler signatures.
    """

    step_id: str = ""
    workflow_params: dict[str, Any] = None
    step_state: dict[str, Any] = None

    def __post_init__(self):
        if self.workflow_params is None:
            self.workflow_params = {}
        if self.step_state is None:
            self.step_state = {}


@dataclass(frozen=True)
class Arg:
    """Parameter metadata for workflow CLI arguments."""

    description: str = ""
    default: Any = inspect.Parameter.empty
    min: int | float | None = None
    max: int | float | None = None
    choices: tuple[str, ...] | None = None
    required: bool = False


@dataclass(frozen=True)
class StepDef:
    """Step definition for workflow introspection.

    The phase, handler, and next fields are retained for backward compatibility
    with modules that define full workflow graphs. The execution engine that
    dispatched on these was removed, but modules still pass them to StepDef.
    """

    id: str
    title: str
    actions: list[str] = None
    phase: str | None = None
    handler: Any = None
    next: dict | None = None

    def __post_init__(self):
        if self.actions is None:
            object.__setattr__(self, 'actions', [])


class Workflow:
    """Workflow definition for introspection and validation."""

    _module_path: str | None = None

    def __init__(
        self,
        name: str,
        *steps: StepDef,
        entry_point: str | None = None,
        description: str = "",
        validate: bool = True,
    ):
        ids = [s.id for s in steps]
        if dupes := [x for x in ids if ids.count(x) > 1]:
            raise ValueError(f"Duplicate step IDs: {set(dupes)}")

        self.name = name
        self.description = description
        self.steps = {s.id: s for s in steps}
        self._step_order = [s.id for s in steps]
        self._params: dict[str, list[dict]] = {}
        self.entry_point = entry_point or steps[0].id

        if validate:
            self._validate()

    def _validate(self):
        """Validate workflow structure."""
        if self.entry_point not in self.steps:
            raise ValueError(f"entry_point '{self.entry_point}' not in steps")

    @property
    def total_steps(self) -> int:
        return len(self.steps)
