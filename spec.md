# MathQuest - Product Specification

## Product Overview
MathQuest is a gamified CLI-based learning tool designed to help a 9-year-old master multiplication tables from 1×1 to 20×10. The application uses adaptive learning, daily challenges, and a points/streaks system to motivate consistent practice and track progress over time.

## Target User
- **Primary User**: 9-year-old child learning multiplication
- **Secondary User**: Parent monitoring progress
- **Skill Level**: Learning multiplication tables, targeting mastery of tables 1-20 (multiplied by 1-10)

## Core Objectives
1. Make multiplication practice engaging through gamification
2. Build automaticity with multiplication facts through daily practice
3. Focus practice on areas where the child struggles (adaptive learning)
4. Provide visible progress tracking to motivate continued use
5. Teach multiplication concepts through helpful hints

---

## MVP Features

### 1. Daily Challenge Mode
**Description**: The primary interaction mode where the child completes a daily set of multiplication problems.

**Specifications**:
- Each daily challenge contains 10-15 multiplication problems
- Problems are selected adaptively based on past performance
- Problems cover the full range of 1×1 to 20×10 (200 total possible problems)
- Algorithm prioritizes problems with lower accuracy rates
- First-time users receive a balanced mix until performance data is collected

**User Flow**:
1. Launch application via CLI command (e.g., `mathquest start`)
2. System displays: "Welcome to MathQuest! Today's Challenge: 12 problems"
3. System presents problems one at a time
4. Child enters answer
5. System provides immediate feedback (correct/incorrect)
6. If incorrect: display hint and allow retry (up to 2-3 additional attempts)
7. Move to next problem
8. At end: display session summary with points earned

### 2. Points and Streaks System
**Description**: Gamification mechanic to encourage daily practice and accuracy.

**Points System**:
- **Correct on 1st attempt**: 10 points
- **Correct on 2nd attempt**: 5 points
- **Correct on 3rd attempt**: 2 points
- **Wrong after 3 attempts**: 0 points (system shows correct answer)
- **Speed bonus** (optional for MVP): +5 points if answered in <3 seconds

**Streaks System**:
- Track consecutive days of completing a daily challenge
- Display current streak prominently
- Celebrate milestone streaks (3-day, 7-day, 30-day, etc.)

### 3. Adaptive Problem Selection
**Description**: Algorithm that selects problems based on historical performance.

**Algorithm Logic**:
- Track accuracy rate for each of the 200 multiplication problems (1×1 through 20×10)
- Weight problem selection toward:
  - Problems with <70% accuracy rate (high priority)
  - Problems with 70-85% accuracy rate (medium priority)
  - Problems with >85% accuracy rate (low priority - occasional review)
- Include at least 2-3 "confidence builders" (known problems) per session
- Ensure variety - don't repeat same problem in single session

**Initial State**:
- Before data is collected, use mixed difficulty progression:
  - 50% from tables 1-10 (e.g., 3×7, 8×4)
  - 30% from tables 11-15 (e.g., 12×6, 14×9)
  - 20% from tables 16-20 (e.g., 18×5, 20×8)

### 4. Educational Hints System
**Description**: When answer is incorrect, provide pedagogical hint before allowing retry.

**Hint Strategy - Repeated Addition**:
- For problem `a × b`, display: "Think: " + repeated addition
- Example: For 4×7, show "Think: 7 + 7 + 7 + 7 = ?"
- Special case: For large problems like 18×9, use: "Think: 9 added together 18 times"
- After showing hint, allow child to try again

**Retry Logic**:
1. First wrong answer → Show hint, allow retry
2. Second wrong answer → Show hint again with encouragement, allow final retry
3. Third wrong answer → Show correct answer and explanation, move to next problem

### 5. Detailed Progress Tracking
**Description**: Comprehensive statistics to help child and parent understand progress.

**Metrics to Track**:
- Total problems attempted
- Total problems correct (overall accuracy %)
- Current streak (days)
- Longest streak achieved
- Total points earned
- Per-problem accuracy (for each of 200 problems)
- Session history (date, problems attempted, accuracy, points earned)
- Weak areas (multiplication tables with <70% accuracy)
- Mastered areas (multiplication tables with >90% accuracy)

**Display Options**:
- `mathquest stats` - Show overview statistics
- `mathquest stats --detailed` - Show per-table breakdown
- `mathquest stats --weak` - Show only problem areas needing practice
- `mathquest stats --history` - Show last 10 sessions

### 6. Data Persistence
**Description**: Store all progress data in SQLite database.

**Database Schema** (see Technical Requirements section below)

---

## Technical Requirements

### Platform
- **Type**: Command-line interface (CLI) application
- **Language**: Python (recommended for rapid development, cross-platform support, and SQLite integration)
- **Distribution**: Executable script that can be run via terminal

### Data Storage
**SQLite Database**: `~/.mathquest/mathquest.db`

**Schema**:

```sql
-- User profile (single user for MVP)
CREATE TABLE profile (
    id INTEGER PRIMARY KEY,
    name TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_points INTEGER DEFAULT 0,
    current_streak INTEGER DEFAULT 0,
    longest_streak INTEGER DEFAULT 0,
    last_practice_date DATE
);

-- Problem performance tracking (one row per unique multiplication problem)
CREATE TABLE problem_stats (
    id INTEGER PRIMARY KEY,
    multiplier_a INTEGER,
    multiplier_b INTEGER,
    times_attempted INTEGER DEFAULT 0,
    times_correct INTEGER DEFAULT 0,
    accuracy_rate REAL DEFAULT 0.0,
    last_attempted TIMESTAMP,
    UNIQUE(multiplier_a, multiplier_b)
);

-- Session history
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_date DATE,
    problems_attempted INTEGER,
    problems_correct INTEGER,
    points_earned INTEGER,
    session_accuracy REAL,
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Individual attempt log (for detailed analysis)
CREATE TABLE attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER,
    problem_id INTEGER,
    user_answer INTEGER,
    correct_answer INTEGER,
    is_correct BOOLEAN,
    attempts_needed INTEGER,
    points_awarded INTEGER,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES sessions(id),
    FOREIGN KEY (problem_id) REFERENCES problem_stats(id)
);
```

### CLI Commands
```bash
# Start daily challenge
mathquest start

# View statistics
mathquest stats [--detailed|--weak|--history]

# Reset progress (with confirmation)
mathquest reset

# View help
mathquest help

# Version info
mathquest --version
```

### Dependencies
- Python 3.8+
- SQLite3 (built-in with Python)
- Click or argparse (for CLI interface)
- tabulate (for formatted stats display)
- colorama (for colored terminal output - optional but nice for engagement)

---

## User Experience Flow

### First-Time User Experience
1. User runs `mathquest start`
2. System detects no existing profile
3. Display welcome message:
   ```
   🎮 Welcome to MathQuest! 🎮

   Let's help you master multiplication!
   What's your name? _
   ```
4. Create profile and database
5. Begin first daily challenge

### Daily Practice Flow
1. User runs `mathquest start`
2. System checks if challenge already completed today
   - If yes: "You've already completed today's challenge! Come back tomorrow."
   - If no: Proceed to challenge
3. Display status:
   ```
   📊 Your Stats
   Current Streak: 5 days 🔥
   Total Points: 487

   Today's Challenge: 12 problems
   Ready? (Press Enter)
   ```
4. For each problem:
   ```
   Problem 1/12

   8 × 13 = ?
   Your answer: _
   ```
5. Immediate feedback:
   - **Correct**: "✓ Correct! +10 points"
   - **Incorrect**:
     ```
     ✗ Not quite!
     Hint: Think: 13 + 13 + 13 + 13 + 13 + 13 + 13 + 13 = ?
     Try again: _
     ```
6. Session summary:
   ```
   🎉 Challenge Complete! 🎉

   Problems Correct: 10/12 (83%)
   Points Earned: 94
   Total Points: 581

   Streak: 6 days! 🔥

   Great work! See you tomorrow!
   ```

### Viewing Statistics
```bash
$ mathquest stats

📊 MathQuest Progress Report

Overall Performance
├─ Total Problems Solved: 144
├─ Overall Accuracy: 87%
├─ Total Points: 1,247
└─ Current Streak: 12 days 🔥

Recent Performance (Last 7 days)
├─ Sessions Completed: 7
├─ Average Accuracy: 89%
└─ Improvement: +4% 📈

Areas to Work On
├─ 17 × 8 (42% accuracy)
├─ 19 × 9 (50% accuracy)
└─ 16 × 7 (58% accuracy)

Mastered Facts: 78/200 (39%)

Keep going! 🚀
```

---

## Adaptive Algorithm Details

### Problem Selection Algorithm (Pseudocode)

```python
def select_daily_problems(num_problems=12):
    """
    Select problems weighted toward weak areas
    """
    problems = []

    # Get all 200 problems with their accuracy rates
    all_problems = get_all_problems_with_stats()

    # Categorize problems
    weak = [p for p in all_problems if p.accuracy < 0.70]
    medium = [p for p in all_problems if 0.70 <= p.accuracy < 0.85]
    strong = [p for p in all_problems if p.accuracy >= 0.85]
    unattempted = [p for p in all_problems if p.times_attempted == 0]

    # Distribution strategy
    if len(unattempted) > 50:
        # Early learning phase - balanced introduction
        problems.extend(random.sample(unattempted, min(8, len(unattempted))))
        problems.extend(random.sample(weak or medium or strong,
                                     num_problems - len(problems)))
    else:
        # Adaptive phase - focus on weaknesses
        weak_count = min(len(weak), int(num_problems * 0.50))  # 50% weak
        medium_count = min(len(medium), int(num_problems * 0.30))  # 30% medium
        strong_count = num_problems - weak_count - medium_count  # 20% strong

        problems.extend(random.sample(weak, weak_count))
        problems.extend(random.sample(medium, medium_count))
        problems.extend(random.sample(strong, strong_count))

    # Shuffle to avoid pattern recognition
    random.shuffle(problems)

    return problems[:num_problems]
```

### Accuracy Calculation
```python
def update_problem_accuracy(problem_id, was_correct):
    """
    Update rolling accuracy for a specific problem
    """
    problem = get_problem_stats(problem_id)
    problem.times_attempted += 1
    if was_correct:
        problem.times_correct += 1

    problem.accuracy_rate = problem.times_correct / problem.times_attempted
    save_problem_stats(problem)
```

---

## Success Metrics

### Usage Metrics (Primary)
- Daily active usage (goal: 5+ days per week)
- Streak maintenance (goal: average streak >7 days)
- Session completion rate (goal: >90% of started sessions completed)

### Learning Metrics (Primary)
- Overall accuracy improvement over time (goal: +10% after 2 weeks)
- Number of mastered problems (>90% accuracy) (goal: 50% of all problems within 4 weeks)
- Reduction in weak areas (goal: <10% of problems below 70% accuracy after 4 weeks)

### Engagement Metrics (Secondary)
- Total points accumulated
- Longest streak achieved
- Time to complete daily challenge (should decrease over time as automaticity improves)

---

## Out of Scope for MVP

The following features are explicitly **NOT** included in the MVP to keep scope manageable:

### Excluded Features
1. **Multiple user profiles** - Single user only for MVP
2. **Audio/visual animations** - CLI only, no sound effects or fancy graphics
3. **Timed speed challenges** - Focus on accuracy first; speed challenges can be added later
4. **Achievement badges system** - Points and streaks only; badges are a future enhancement
5. **Division/addition/subtraction** - Multiplication only for MVP
6. **Custom problem sets** - Adaptive algorithm only; no manual selection of specific tables
7. **Practice mode** - Daily challenge only; no free practice mode for MVP
8. **Mobile/web version** - CLI only for MVP
9. **Parent dashboard** - Stats via CLI only; no separate parent view
10. **Social features** - No leaderboards, sharing, or comparison with other users
11. **Hint variations** - Only repeated addition hints; no decomposition or related facts strategies
12. **Export data** - No CSV export or external reporting for MVP

### Potential Phase 2 Features (Post-MVP)
- Achievement badges and unlockables
- Timed challenge mode
- Practice mode (free practice on specific tables)
- Additional hint strategies (decomposition, related facts)
- Data export for parent review
- Web/mobile version
- Multiple user profiles
- Milestone celebrations with ASCII art

---

## Implementation Plan (High-Level)

### Phase 1: Core Infrastructure
1. Set up CLI framework with command routing
2. Implement SQLite database schema and connection management
3. Create data models for Profile, ProblemStats, Sessions, Attempts
4. Build database initialization and migration system

### Phase 2: Daily Challenge Logic
1. Implement problem selection algorithm
2. Build challenge session flow (present problems, capture input)
3. Add answer validation and hint generation
4. Implement retry logic and attempt tracking

### Phase 3: Progress Tracking
1. Build stats calculation engine
2. Create formatted stats display (overview, detailed, weak areas, history)
3. Implement points and streaks calculation
4. Add session summary generation

### Phase 4: Polish & Testing
1. Add input validation and error handling
2. Implement reset functionality with confirmation
3. Create help documentation and --version flag
4. End-to-end testing with sample data
5. User testing with target child

---

## Technical Considerations

### Input Validation
- Accept only integer inputs for answers
- Handle invalid input gracefully (e.g., letters, special characters)
- Allow "quit" or "exit" command to abandon session safely

### Edge Cases
- First day usage (no historical data)
- Multiple attempts on same day (prevent gaming the streak system)
- Database corruption or missing file (graceful degradation + rebuild)
- All problems mastered (continue practice with even distribution)

### Performance
- Database queries should be optimized for quick problem selection (<100ms)
- Stats calculation should be cached when possible
- Session should feel snappy and responsive

### Data Integrity
- Atomic session writes (all-or-nothing)
- Backup reminder for parent (database location clearly documented)
- Date handling should account for timezone (use local date, not UTC)

---

## Open Questions / Decisions Needed

1. **Exact number of problems per daily challenge**: 10, 12, or 15?
   - Recommendation: Start with 12 (good balance of practice vs. time commitment)

2. **Number of retry attempts**: 2 or 3 total attempts?
   - Recommendation: 3 attempts (initial + 2 retries) for adequate learning opportunity

3. **Speed bonus points**: Include in MVP or defer?
   - Recommendation: Defer to Phase 2 (focus on accuracy first)

4. **CLI color support**: Use colored output or plain text?
   - Recommendation: Use colored output (better engagement) with fallback to plain text

5. **Problem randomization**: Should 7×8 and 8×7 be treated as the same problem or separate?
   - Recommendation: Treat as separate problems (teaches commutative property and provides more practice opportunities)

---

## File Structure (Proposed)

```
mathquest/
├── mathquest/
│   ├── __init__.py
│   ├── cli.py              # CLI interface and command routing
│   ├── database.py         # Database connection and schema management
│   ├── models.py           # Data models (Profile, ProblemStats, etc.)
│   ├── challenge.py        # Daily challenge logic
│   ├── adaptive.py         # Problem selection algorithm
│   ├── stats.py            # Statistics calculation and display
│   ├── hints.py            # Hint generation logic
│   └── utils.py            # Helper functions
├── tests/
│   ├── test_adaptive.py
│   ├── test_challenge.py
│   └── test_stats.py
├── spec.md                 # This file
├── README.md               # User-facing documentation
├── requirements.txt        # Python dependencies
├── setup.py                # Package setup
└── .gitignore
```

---

## Appendix: All 200 Multiplication Problems

The application will track accuracy for all problems in the range:
- **1 × 1** through **1 × 10** (10 problems)
- **2 × 1** through **2 × 10** (10 problems)
- **3 × 1** through **3 × 10** (10 problems)
- ...
- **20 × 1** through **20 × 10** (10 problems)

**Total**: 20 × 10 = 200 unique multiplication problems

**Examples of problems in scope**:
- Easy range: 2×3=6, 5×4=20, 8×7=56
- Medium range: 12×6=72, 14×8=112, 11×9=99
- Hard range: 17×9=153, 19×8=152, 20×10=200

Note: Treating a×b and b×a as separate problems doubles practice opportunities and reinforces the commutative property.

---

**Document Version**: 1.1
**Created**: 2026-01-07
**Last Updated**: 2026-01-07
**Status**: Ready for Development
**Change Log**: v1.1 - Updated multiplication range from 20×20 (400 problems) to 20×10 (200 problems)
