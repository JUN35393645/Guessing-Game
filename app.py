from decimal import Decimal, InvalidOperation

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from game_logic import format_amount, parse_comments


app = FastAPI(title="Property Price Guessing Game")


class RankRequest(BaseModel):
    target: str
    comments: str


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return PAGE


@app.post("/api/rank")
def rank_guesses(request: RankRequest) -> dict:
    try:
        target = Decimal(request.target)
    except InvalidOperation as error:
        raise HTTPException(
            status_code=422, detail="Enter a valid actual property price."
        ) from error
    if not target.is_finite() or target < 0:
        raise HTTPException(
            status_code=422, detail="The actual property price must be zero or more."
        )

    guesses, skipped = parse_comments(request.comments)
    ranked = sorted(
        guesses,
        key=lambda guess: (
            abs(guess.amount - target),
            guess.minutes_after_midnight,
        ),
    )
    return {
        "guesses": [
            {
                "name": guess.name,
                "amount": format_amount(guess.amount),
                "difference": format_amount(abs(guess.amount - target)),
                "time": guess.time_text or "Time not detected",
            }
            for guess in ranked
        ],
        "skipped": skipped,
    }


PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Property Price Guessing Game</title>
  <style>
    :root { color-scheme: light; font-family: system-ui, sans-serif; color: #17211d; background: #f3f6f4; }
    * { box-sizing: border-box; }
    body { margin: 0; }
    main { max-width: 900px; margin: 36px auto; padding: 0 18px 48px; }
    h1 { margin-bottom: 8px; }
    .intro, .help { color: #53615a; line-height: 1.55; }
    .card { background: white; border: 1px solid #dfe7e2; border-radius: 12px; padding: 22px; margin-top: 20px; box-shadow: 0 3px 14px #17211d0a; }
    .tabs { display: flex; gap: 8px; flex-wrap: wrap; }
    button { font: inherit; cursor: pointer; border: 0; border-radius: 8px; padding: 10px 15px; background: #e8eee9; color: #17211d; }
    button.active, button.primary { color: white; background: #177245; }
    button:disabled { opacity: .5; cursor: not-allowed; }
    label { display: block; font-weight: 650; margin: 18px 0 7px; }
    input, textarea { width: 100%; padding: 11px 12px; border: 1px solid #cbd6cf; border-radius: 8px; font: inherit; }
    textarea { min-height: 210px; resize: vertical; }
    .result { margin-top: 20px; padding: 16px; border-radius: 9px; background: #edf7f0; line-height: 1.7; white-space: pre-line; }
    .notice { color: #53615a; margin: 12px 0; }
    .error { color: #a32121; }
    .table-wrap { overflow-x: auto; }
    table { border-collapse: collapse; width: 100%; margin-top: 10px; text-align: left; }
    th, td { padding: 10px; border-bottom: 1px solid #e4eae6; white-space: nowrap; }
    th { color: #53615a; font-size: .9rem; }
    @media (max-width: 600px) { main { margin-top: 20px; } .card { padding: 16px; } }
  </style>
</head>
<body>
<main>
  <h1>Property Price Guessing Game</h1>
  <p class="intro">Choose a round, enter the actual property price, then paste the copied Facebook comments. Guesses are ranked by closeness; ties go to the earlier comment.</p>
  <p class="help">The app reads the answer name beside the amount, not the Facebook profile name. Currency symbols are ignored, so use the same currency for the target and guesses. Review the results before announcing a winner.</p>
  <section class="card">
    <div class="tabs" role="tablist" aria-label="Game rounds">
      <button class="active" type="button" data-round="0">Round 1</button>
      <button type="button" data-round="1">Round 2</button>
      <button type="button" data-round="2">Round 3</button>
    </div>
    <label for="target">Actual property price</label>
    <input id="target" type="number" min="0" step="any" placeholder="For example: 85000">
    <label for="comments">Paste the Facebook comments</label>
    <textarea id="comments" placeholder="Paste the copied comments here. Facebook line breaks are not required."></textarea>
    <div id="status" class="notice" aria-live="polite">Enter a price and paste comments to see the ranking.</div>
    <div id="winner" class="result" hidden></div>
    <button id="next" class="primary" type="button" disabled>Next ranked answer</button>
    <div id="skipped" class="notice"></div>
    <h2>Ranked answers</h2>
    <div class="table-wrap">
      <table>
        <thead><tr><th>Rank</th><th>Name in answer</th><th>Guess</th><th>Difference</th><th>Time</th></tr></thead>
        <tbody id="results"></tbody>
      </table>
    </div>
  </section>
</main>
<script>
  const rounds = Array.from({length: 3}, () => ({target: "", comments: "", guesses: [], skipped: 0, index: 0, requestId: 0, timer: null}));
  let activeRound = 0;
  const targetInput = document.getElementById("target");
  const commentsInput = document.getElementById("comments");
  const statusBox = document.getElementById("status");
  const winnerBox = document.getElementById("winner");
  const nextButton = document.getElementById("next");
  const skippedBox = document.getElementById("skipped");
  const resultsBody = document.getElementById("results");

  function showRound(index) {
    activeRound = index;
    document.querySelectorAll("[data-round]").forEach((button) => {
      button.classList.toggle("active", Number(button.dataset.round) === index);
    });
    const round = rounds[index];
    targetInput.value = round.target;
    commentsInput.value = round.comments;
    render();
  }

  function addCell(row, value) {
    const cell = document.createElement("td");
    cell.textContent = value;
    row.appendChild(cell);
  }

  function render() {
    const round = rounds[activeRound];
    resultsBody.replaceChildren();
    skippedBox.textContent = round.skipped
      ? `${round.skipped} comment(s) skipped because a clear name and single amount could not be identified.`
      : "";
    if (!round.guesses.length) {
      winnerBox.hidden = true;
      nextButton.disabled = true;
      return;
    }
    const winner = round.guesses[round.index];
    winnerBox.hidden = false;
    winnerBox.textContent =
      `Best answer - rank ${round.index + 1} of ${round.guesses.length}\\n` +
      `Name in answer: ${winner.name}\\nGuess: ${winner.amount}\\n` +
      `Submitted: ${winner.time}\\nDifference: ${winner.difference}`;
    nextButton.disabled = round.index >= round.guesses.length - 1;
    round.guesses.forEach((guess, index) => {
      const row = document.createElement("tr");
      addCell(row, String(index + 1));
      addCell(row, guess.name);
      addCell(row, guess.amount);
      addCell(row, guess.difference);
      addCell(row, guess.time);
      resultsBody.appendChild(row);
    });
  }

  async function calculate(roundIndex) {
    const round = rounds[roundIndex];
    const requestId = ++round.requestId;
    if (!round.target || !round.comments.trim()) {
      if (activeRound === roundIndex) {
        statusBox.className = "notice";
        statusBox.textContent = "Enter a price and paste comments to see the ranking.";
      }
      return;
    }
    if (activeRound === roundIndex) {
      statusBox.className = "notice";
      statusBox.textContent = "Checking comments…";
    }
    try {
      const response = await fetch("/api/rank", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({target: round.target, comments: round.comments})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Could not check these comments.");
      if (requestId !== round.requestId) return;
      round.guesses = data.guesses;
      round.skipped = data.skipped;
      if (activeRound === roundIndex) {
        statusBox.className = "notice";
        statusBox.textContent = round.guesses.length
          ? `${round.guesses.length} valid guess(es) found.`
          : "No clear name-and-amount guesses found.";
        render();
      }
    } catch (error) {
      if (requestId !== round.requestId || activeRound !== roundIndex) return;
      statusBox.className = "notice error";
      statusBox.textContent = error.message || "Could not check these comments.";
    }
  }

  function scheduleCalculate() {
    const roundIndex = activeRound;
    const round = rounds[roundIndex];
    round.target = targetInput.value;
    round.comments = commentsInput.value;
    round.index = 0;
    round.guesses = [];
    round.skipped = 0;
    render();
    clearTimeout(round.timer);
    round.timer = setTimeout(() => calculate(roundIndex), 300);
  }

  document.querySelectorAll("[data-round]").forEach((button) => {
    button.addEventListener("click", () => showRound(Number(button.dataset.round)));
  });
  targetInput.addEventListener("input", scheduleCalculate);
  commentsInput.addEventListener("input", scheduleCalculate);
  nextButton.addEventListener("click", () => {
    const round = rounds[activeRound];
    if (round.index < round.guesses.length - 1) {
      round.index += 1;
      render();
    }
  });
</script>
</body>
</html>"""
