from core.models import Session

# --- tunable constants ---
WEEKS_WITHOUT_PROGRESS_WARNING = 2   # Jerry: should go up in weight at least every 1-2 weeks
GRINDER_PENALTY_WEEKS = 1             # how many weeks a grinder session adds to the delay


def weeks_since_last_progress(sessions: list[Session]) -> int:
    """
    How many weeks has it been since the lifter's top set (by kg) actually increased?
    Sessions are assumed to be sorted oldest to newest.
    This is Jerry's main signal: progress in weight every 1-2 weeks, or something's off.
    """
    if len(sessions) < 2:
        return 0

    best_so_far = sessions[0].top_set().weight_in_kg()
    weeks_stalled = 0

    for session in sessions[1:]:
        top = session.top_set()
        if top is None:
            continue
        current = top.weight_in_kg()
        if current > best_so_far:
            best_so_far = current
            weeks_stalled = 0
        else:
            weeks_stalled += 1

    return weeks_stalled


def had_a_grinder(session: Session) -> bool:
    """Did any set in this session get flagged as a genuine grind?"""
    return any(s.was_grinder for s in session.sets)
    # any() returns True the moment it finds one matching set, False if none match


def recommend_peak_week(sessions: list[Session]) -> int:
    """
    Given the sessions completed so far, recommend which week the PR attempt
    should now target (originally week 4), based on Jerry's two rules:
    progression every 1-2 weeks, and avoiding grinders.
    """
    delay_weeks = 0

    stalled = weeks_since_last_progress(sessions)
    if stalled >= WEEKS_WITHOUT_PROGRESS_WARNING:
        delay_weeks += 1   # not progressing on schedule -> push the peak back

    grinder_count = sum(1 for session in sessions if had_a_grinder(session))
    delay_weeks += grinder_count * GRINDER_PENALTY_WEEKS
    # every session with a grinder adds its own delay, per Jerry: "they take too much out of you"

    return 4 + delay_weeks