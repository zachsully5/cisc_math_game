@route
def start_game(
    state: State, difficulty: str, rounds: str, timer: str
) -> Page:
    """Save the selected settings and begin a new game."""
    if difficulty not in DIFFICULTIES:
        difficulty = "easy"

    if rounds not in ROUND_OPTIONS:
        rounds = "5"

    if timer not in TIMER_OPTIONS:
        timer = "30"

    state.difficulty = difficulty
    state.total_rounds = int(rounds)
    state.timer_limit = int(timer)
    state.current_round = 1
    state.streak = 0
    state.score = 0
    state.highest_streak = 0
    state.questions = []
    state.recorded = False

    state.questions.append(make_question(state.difficulty))
    return game_page(state)


@route
def submit_answer(state: State, answer: str) -> Page:
    """Check the submitted answer and update the score and streak."""
    if len(state.questions) == 0:
        return settings_page(state)

    current_question = state.questions[-1]
    cleaned_answer = answer.strip()

    # Math questions in this game have non-negative whole-number answers.
    if not cleaned_answer.isdigit():
        return Page(state, [
            Header("Please Enter a Number"),
            Header("Your answer must contain digits only."),
            Button("Try Again", "game_page"),
        ])

    current_question.user_answer = cleaned_answer
    current_question.time_used = 0

    if int(cleaned_answer) == current_question.answer:
        current_question.correct = True
        state.score += POINTS_PER_ANSWER
        state.streak += 1

        if state.streak > state.highest_streak:
            state.highest_streak = state.streak
    else:
        current_question.correct = False
        state.streak = 0

    return result_page(state)


@route
def timeout(state: State) -> Page:
    """Record that the player ran out of time on the current question."""
    if len(state.questions) == 0:
        return settings_page(state)

    current_question = state.questions[-1]
    current_question.user_answer = "Timed out"
    current_question.correct = False
    current_question.time_used = state.timer_limit
    state.streak = 0

    return result_page(state)


@route
def next_round(state: State) -> Page:
    """Move to the next question or finish the game."""
    if state.current_round >= state.total_rounds:
        return summary_page(state)

    state.current_round += 1
    state.questions.append(make_question(state.difficulty))
    return game_page(state)
