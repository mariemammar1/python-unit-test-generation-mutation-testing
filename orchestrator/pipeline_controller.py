class PipelineController:
    """
    Controls the improvement loop of the testing pipeline.

    The controller limits the number of improvement iterations
    and decides whether another iteration is allowed.
    """

    def __init__(self, max_iterations: int = 3):
        if max_iterations < 0:
            raise ValueError("max_iterations cannot be negative")

        self.max_iterations = max_iterations
        self.current_iteration = 0

    def can_improve(self) -> bool:
        """
        Checks whether another improvement iteration is allowed.
        """
        return self.current_iteration < self.max_iterations

    def start_iteration(self) -> int:
        """
        Starts a new improvement iteration if the limit allows it.
        """
        if not self.can_improve():
            raise RuntimeError("Maximum improvement iterations reached")

        self.current_iteration += 1

        return self.current_iteration
    
    def should_continue(self, surviving_mutants: int) -> bool:
        """
        Decides whether another improvement iteration is useful.

        The loop continues only if:
        - surviving mutants remain;
        - the iteration limit has not been reached.
        """
        if surviving_mutants < 0:
            raise ValueError("surviving_mutants cannot be negative")

        return surviving_mutants > 0 and self.can_improve()
