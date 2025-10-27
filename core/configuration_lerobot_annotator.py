"""
Configuration dataclass for Lerobot annotator.
"""

from dataclasses import dataclass, field
from typing import List, Optional

from .configuration_operators import OperatorConfig


@dataclass
class LerobotAnnotatorConfig:
    """
    Configuration for Lerobot annotator.
    Params:
    - repo_id: The ID of the repository to annotate.
    - video_backend: The video backend to use (optional).
    - operators: A list of operator configurations to apply.
    """
    repo_id: str
    video_backend: Optional[str] = None
    operators: List[OperatorConfig] = field(default_factory=list)