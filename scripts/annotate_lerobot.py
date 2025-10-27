import draccus
import os
import sys
from rich import print

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.lerobot_annotator import (
    LerobotAnnotatorConfig,
    get_lerobot_annotator,
)
from core.operators import (
    PositionOperatorConfig,
    AngleOperatorConfig,
    GripperOperatorConfig,
    PositionRotationOperatorConfig,
    MovementOperatorConfig,
    VelocityOperatorConfig,
    AccelerationOperatorConfig,
    GripperMovementOperatorConfig,
    GripperSummaryOperatorConfig,
    MovementSummaryOperatorConfig,
    GripperMovementSummaryOperatorConfig,
    VelocitySummaryOperatorConfig,
    AccelerationSummaryOperatorConfig,
)


@draccus.wrap()
def main(config: LerobotAnnotatorConfig):
    print('Lerobot Annotator Configuration:')
    print(config)
    annotator = get_lerobot_annotator(config)
    annotator.annotate()


if __name__ == '__main__':
    main()