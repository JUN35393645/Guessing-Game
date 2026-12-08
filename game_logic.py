import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


TIMESTAMP_PATTERN = re.compile(
    r"\bat\s+(\d{1,2}):(\d{2})(?::(\d{2}))?\b", re.IGNORECASE
)
AMOUNT_PATTERN = re.compile(
    r"(?<![\w.])(?:RM|MYR|USD|\$)?\s*"
    r"(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?\s*"
    r"(?:RM|MYR|USD)?(?=$|[\s.;!?·]|Reply|See translation|See thread|,(?!\d))",
    re.IGNORECASE,
)
FACEBOOK_LABELS = (
    "reply",
    "see translation",
    "see thread",
    "like",
    "edited",
)
FACEBOOK_BOUNDARY_PATTERN = re.compile(
    r"(?i)See translation|See thread|See more|Comments|"
    r"Reply(?=See translation|See thread|\s|$)"
)


@dataclass(frozen=True)
class Guess:
    name: str
    amount: Decimal
    time_text: str
    minutes_after_midnight: int
    comment: str


def _is_facebook_label(line: str) -> bool:
    cleaned = line.strip().lower()
    if not cleaned or not any(character.isalnum() for character in cleaned):
        return True
    return cleaned in FACEBOOK_LABELS or cleaned.startswith("replying to ")


def _amounts_in(text: str) -> list[Decimal]:
    amounts = []
    for match in AMOUNT_PATTERN.finditer(text):
        number = match.group(1).replace(",", "")
        if match.group(2):
            number += "." + match.group(2)
        try:
            amounts.append(Decimal(number))
        except InvalidOperation:
            continue
    return amounts


def _answer_name(text: str) -> str:
    without_reply_context = re.sub(
        r"(?i)Replying to .*?(?=See thread|See translation)",
        " ",
        text,
    )
    without_labels = re.sub(
        r"(?i)See translation|See thread|See more|Reply", " ", without_reply_context
    )
    without_amounts = AMOUNT_PATTERN.sub(" ", without_labels)
    name = without_amounts.strip(" \t\r\n·:;,=-|()[]{}\"'")
    if not name or len(name.split()) > 6:
        return ""
    if not all(
        character.isalpha() or character in " '-’."
        for character in name
    ):
        return ""
    return name


def parse_comments(text: str) -> tuple[list[Guess], int]:
    """Extract clear name-and-amount guesses from pasted Facebook comments."""
    markers = []
    for match in TIMESTAMP_PATTERN.finditer(text):
        hour, minute = int(match.group(1)), int(match.group(2))
        if hour < 24 and minute < 60:
            markers.append(
                (
                    match.start(),
                    match.end(),
                    f"{hour:02d}:{minute:02d}",
                    hour * 60 + minute,
                )
            )

    def profile_before(position: int) -> tuple[int, str]:
        boundaries = list(FACEBOOK_BOUNDARY_PATTERN.finditer(text, 0, position))
        start = boundaries[-1].end() if boundaries else 0
        profile = text[start:position].strip(" ·\u00a0\t\r\n")
        return start, profile

    guesses = []
    skipped = 0
    if markers:
        headers = [profile_before(marker[0]) for marker in markers]
        for marker_index, (start, end, time_text, minutes) in enumerate(markers):
            _, facebook_author = headers[marker_index]
            comment_end = (
                headers[marker_index + 1][0]
                if marker_index + 1 < len(markers)
                else len(text)
            )
            comment = text[end:comment_end].strip(" ·\u00a0\t\r\n")
            amounts = set(_amounts_in(comment))
            answer_name = _answer_name(comment)
            if not facebook_author or not answer_name or len(amounts) != 1:
                skipped += 1
                continue
            guesses.append(
                Guess(answer_name, amounts.pop(), time_text, minutes, comment)
            )
        return guesses, skipped

    for line in text.replace("\r\n", "\n").replace("\r", "\n").splitlines():
        if _is_facebook_label(line):
            continue
        amounts = set(_amounts_in(line))
        answer_name = _answer_name(line)
        if len(amounts) != 1 or not answer_name:
            if line.strip():
                skipped += 1
            continue
        guesses.append(
            Guess(answer_name, amounts.pop(), "", len(guesses), line.strip())
        )
    return guesses, skipped


def format_amount(amount: Decimal) -> str:
    if amount == amount.to_integral_value():
        return f"{amount:,.0f}"
    return f"{amount:,.2f}".rstrip("0").rstrip(".")
