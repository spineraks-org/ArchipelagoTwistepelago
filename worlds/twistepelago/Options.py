from Options import PerGameCommonOptions, Range
from dataclasses import dataclass

class ScoreForGoal(Range):
    """
    This option determines what score you need to reach to finish the game.
    The maximum score in the game is 100.
    """

    display_name = "Score for goal"
    range_start = 20
    range_end = 100
    default = 70
    
@dataclass
class TwistepelagoOptions(PerGameCommonOptions):
    score_for_goal: ScoreForGoal