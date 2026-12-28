def suggest_steps(goal):
    """Starter rule-based planner. This is not a live AI model yet."""
    return [
        f"Write down the exact outcome for: {goal}",
        "Break the outcome into 3 measurable milestones",
        "Choose one small action to complete today",
    ]
