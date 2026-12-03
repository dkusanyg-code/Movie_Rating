"""Movie Rater: a Drafter website for rating movies by category.

The user scores a movie from 1 to 10 in six categories. The site averages
the scores, gives a verdict, and keeps a list of every movie rated.
There is also a watchlist for movies the user wants to see later.
"""
from drafter import *
from bakery import assert_equal
from dataclasses import dataclass

set_website_title("Movie Rater")
set_site_information(
    author="Drew Keefe",
    description=["Rate movies by story, acting, visuals, sound, pacing, "
                "and enjoyment, then keep a list of what is worth watching."],
    sources=["LLM helped write this code"],
    planning=["CS1 Final Project 0.pdf", "CS1 Final Project 1.pdf","Claude_Conversation_Movie_Rater (1).pdf", "Movie_Rater_Conversation (1).pdf","Copy of CS1 Final Project 3_Feedback.pdf"],  # Copy of CS1 Final Project 0_ Pick a Problem.pdf, Copy of CS1 Final Project 1_ Design.pdf
    links=["https://github.com/dkusanyg-code/Movie_Rating"]      # https://dkusanyg-code.github.io/Movie_Rating/
)

# ---------- Theme (cinematic dark + warm gold) ----------
add_website_css(
    "body",
    "background: radial-gradient(circle at top, #202b43 0%, #101827 48%, "
    "#090e18 100%); background-attachment: fixed; color: #eef2f8; "
    "font-family: Arial, Helvetica, sans-serif; line-height: 1.6; "
    "margin: 0; padding: 24px 16px;"
)
add_website_css(
    "body div, body span, body li, body small",
    "color: #eef2f8;"
)
add_website_css(
    "body label, body form",
    "color: #f5c451;"
)
add_website_css(
    "body label",
    "display: block; font-weight: 700; margin: 12px 0 6px 0;"
)
add_website_css(
    "body input[type=text], body input:not([type]), body select, body textarea",
    "width: 100%; max-width: 100%; min-height: 42px; "
    "color: #172033 !important; background-color: #f4f6fa !important; "
    "border: 1px solid #cbd3df !important; border-radius: 9px !important; "
    "padding: 10px 12px !important; font-size: 15px; "
    "box-sizing: border-box;"
)
add_website_css(
    "body select option",
    "color: #172033 !important; background-color: #f4f6fa !important;"
)
add_website_css(
    "body h1, body h2, body h3",
    "color: #f5c451 !important; text-align: center; letter-spacing: 0.6px; "
    "font-family: Georgia, serif; margin-top: 10px; margin-bottom: 16px; "
    "text-shadow: 0 2px 14px rgba(245, 196, 81, 0.25);"
)
add_website_css(
    "body h1",
    "font-size: 40px; line-height: 1.15;"
)
add_website_css(
    "body p",
    "color: #d0dae8; line-height: 1.7;"
)
add_website_css(
    "body input:focus, body textarea:focus, body select:focus",
    "outline: 2px solid #f5c451 !important; outline-offset: 2px;"
)
add_website_css(
    "body input[type=submit], body button",
    "background: linear-gradient(135deg, #ffe082, #e5a324) !important; "
    "color: #141c2e !important; border: 0 !important; "
    "border-radius: 10px !important; padding: 11px 20px !important; "
    "font-size: 15px; font-weight: 700; cursor: pointer; "
    "margin: 6px 5px 6px 0; box-shadow: 0 4px 14px rgba(245, 196, 81, 0.22); "
    "transition: transform 0.15s ease, filter 0.15s ease, box-shadow 0.15s ease;"
)
add_website_css(
    "body input[type=submit]:hover, body button:hover",
    "filter: brightness(1.08); transform: translateY(-2px); "
    "box-shadow: 0 6px 20px rgba(245, 196, 81, 0.38);"
)
add_website_css(
    ".movie-card",
    "transition: transform 0.2s ease, box-shadow 0.2s ease;"
)
add_website_css(
    ".movie-card:hover",
    "transform: translateY(-3px); "
    "box-shadow: 0 14px 32px rgba(245, 196, 81, 0.15) !important;"
)
add_website_css(
    "body hr",
    "border: 0; border-top: 1px solid #344158; margin: 22px 0;"
)
add_website_css(
    "body a",
    "color: #f5c451 !important;"
)
add_website_css(
    "body table",
    "border-collapse: collapse; width: 100%;"
)
add_website_css(
    "body th, body td",
    "padding: 9px; border-bottom: 1px solid #344158;"
)

# Global constants (allowed by the project rules)
GENRES = ["Action", "Comedy", "Drama", "Horror", "Sci-Fi", "Romance", "Other"]
SCORES = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10"]
CATEGORY_NAMES = ["Story", "Acting", "Visuals", "Sound", "Pacing",
                  "Enjoyment"]
SORT_OPTIONS = ["Newest", "Highest Rated"]
CHART_HEIGHT = 100   # pixel height of the tallest histogram bar
MIN_BAR_HEIGHT = 4   # empty buckets still show as a flat line


# Dataclasses
@dataclass
class Movie:
    """A single rated movie with its six category scores."""
    title: str
    genre: str
    overall_rating: float
    verdict: str
    story: int
    acting: int
    visuals: int
    sound: int
    pacing: int
    enjoyment: int
    length: int     # minutes (0 means not given)


@dataclass
class State:
    """Everything the site remembers between pages."""
    movies: list[Movie]
    filter_genre: str
    average_rating: float
    top_movie: str
    watchlist: list[str]
    sort_by: str


# ---------- Helper functions ----------
def get_verdict(rating: float) -> str:
    """Return a short message for an overall rating out of 10."""
    if rating >= 8:
        return "Must Watch"
    elif rating >= 6:
        return "Decent"
    else:
        return "Skip It"


def verdict_color(verdict: str) -> str:
    """Return the card border color for a verdict."""
    if verdict == "Must Watch":
        return "#4cd964"
    elif verdict == "Decent":
        return "#f5c451"
    else:
        return "#ff5c5c"


def calculate_overall(scores: list[int]) -> float:
    """Average a list of scores, rounded to one decimal place."""
    return round(sum(scores) / len(scores), 1)


def calculate_average(movies: list[Movie]) -> float:
    """Return the average overall rating of all movies (0.0 if none)."""
    if len(movies) == 0:
        return 0.0
    total = 0.0
    for movie in movies:
        total = total + movie.overall_rating
    return round(total / len(movies), 1)


def find_top_title(movies: list[Movie]) -> str:
    """Return the title of the highest-rated movie ('None yet' if empty)."""
    if len(movies) == 0:
        return "None yet"
    best = movies[0]
    for movie in movies:
        if movie.overall_rating > best.overall_rating:
            best = movie
    return best.title


def movie_matches_filter(movie: Movie, genre: str) -> bool:
    """Return True if the movie should be shown for the chosen genre."""
    if genre == "All":
        return True
    return movie.genre == genre


def get_scores(movie: Movie) -> list[int]:
    """Return a movie's six scores in the same order as CATEGORY_NAMES."""
    return [movie.story, movie.acting, movie.visuals,
            movie.sound, movie.pacing, movie.enjoyment]


def find_best_index(scores: list[int]) -> int:
    """Return the position of the highest score in the list."""
    best_index = 0
    for i in range(len(scores)):
        if scores[i] > scores[best_index]:
            best_index = i
    return best_index


def find_worst_index(scores: list[int]) -> int:
    """Return the position of the lowest score in the list."""
    worst_index = 0
    for i in range(len(scores)):
        if scores[i] < scores[worst_index]:
            worst_index = i
    return worst_index


def build_score_lines(movie: Movie) -> list[str]:
    """Return one text line per category, like 'Story: 7/10'."""
    scores = get_scores(movie)
    lines = []
    for i in range(len(scores)):
        lines.append(f"{CATEGORY_NAMES[i]}: {scores[i]}/10")
    return lines


def best_genre_text(movies: list[Movie]) -> str:
    """Return the genre with the highest average rating, like 'Drama (8.0/10)'."""
    best_genre = ""
    best_average = -1.0
    for genre in GENRES:
        total = 0.0
        count = 0
        for movie in movies:
            if movie.genre == genre:
                total = total + movie.overall_rating
                count = count + 1
        if count > 0:
            average = round(total / count, 1)
            if average > best_average:
                best_average = average
                best_genre = genre
    if best_genre == "":
        return "None yet"
    return f"{best_genre} ({best_average}/10)"


def count_rating_buckets(movies: list[Movie]) -> list[int]:
    """Count movies in 10 buckets: index 0 is a 1/10 (half a star), index 9 is 10/10.

    Each overall_rating is rounded to the nearest whole number (halves go up).
    """
    counts = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    for movie in movies:
        whole = int(movie.overall_rating + 0.5)
        if whole < 1:
            whole = 1
        if whole > 10:
            whole = 10
        counts[whole - 1] = counts[whole - 1] + 1
    return counts


def bar_height(count: int, max_count: int) -> int:
    """Return a bar height in pixels (empty buckets get a tiny minimum)."""
    if count == 0 or max_count == 0:
        return MIN_BAR_HEIGHT
    height = int(count / max_count * CHART_HEIGHT)
    if height < MIN_BAR_HEIGHT:
        return MIN_BAR_HEIGHT
    return height


def parse_length(text: str) -> int:
    """Turn the length box text into minutes: blank is 0, bad text is -1."""
    text = text.strip()
    if text == "":
        return 0
    if text.isdigit():
        return int(text)
    return -1


def format_length(minutes: int) -> str:
    """Return a readable movie length like '2h 15m' ('Not given' if 0)."""
    if minutes <= 0:
        return "Not given"
    return f"{minutes // 60}h {minutes % 60}m"


def contains_title(titles: list[str], title: str) -> bool:
    """Return True if the title is in the list, ignoring capitalization."""
    wanted = title.strip().lower()
    for existing in titles:
        if existing.strip().lower() == wanted:
            return True
    return False


def without_title(titles: list[str], title: str) -> list[str]:
    """Return a new list with the title removed, ignoring capitalization."""
    wanted = title.strip().lower()
    kept = []
    for existing in titles:
        if existing.strip().lower() != wanted:
            kept.append(existing)
    return kept


def get_movie_titles(movies: list[Movie]) -> list[str]:
    """Return the title of every movie in the list."""
    titles = []
    for movie in movies:
        titles.append(movie.title)
    return titles


def find_movie_index(movies: list[Movie], title: str) -> int:
    """Return the position of the movie with this title (-1 if missing)."""
    wanted = title.strip().lower()
    for i in range(len(movies)):
        if movies[i].title.strip().lower() == wanted:
            return i
    return -1


def sort_movies(movies: list[Movie], sort_by: str) -> list[Movie]:
    """Return a new list sorted 'Newest' first or 'Highest Rated' first."""
    result = []
    if sort_by == "Newest":
        for movie in movies:
            result.insert(0, movie)
        return result
    for movie in movies:
        position = len(result)
        for i in range(len(result)):
            if movie.overall_rating > result[i].overall_rating:
                position = i
                break
        result.insert(position, movie)
    return result


def get_visible_movies(state: State) -> list[Movie]:
    """Return the movies that match the genre filter, in the chosen order."""
    matching = []
    for movie in state.movies:
        if movie_matches_filter(movie, state.filter_genre):
            matching.append(movie)
    return sort_movies(matching, state.sort_by)


def get_visible_titles(state: State) -> list[str]:
    """Return the titles of the visible movies, in the chosen order."""
    return get_movie_titles(get_visible_movies(state))


# ---------- Page pieces ----------
def build_movie_card(movie: Movie, show_scores: bool) -> Div:
    """Return a dark card for one movie; the border color shows the verdict."""
    accent = verdict_color(movie.verdict)
    parts = [
        Div(movie.title,
            style_font_size="25px",
            style_font_weight="bold",
            style_font_family="Georgia, serif",
            style_color="#f5c451",
            style_margin="0 0 4px 0"),
        Div(f"{movie.genre.upper()}  •  {format_length(movie.length)}",
            style_font_size="12px",
            style_letter_spacing="1.5px",
            style_color="#a9b7cc",
            style_margin="0 0 10px 0"),
        Div(
            Span(f"{movie.overall_rating} / 10",
                 style_font_weight="bold",
                 style_font_size="20px",
                 style_color="#ffffff"),
            Span(f"  —  {movie.verdict}",
                 style_font_weight="bold",
                 style_font_size="18px",
                 style_color=accent),
        ),
    ]
    if show_scores:
        scores = get_scores(movie)
        best = find_best_index(scores)
        worst = find_worst_index(scores)
        parts.append(Div(style_border_top="1px solid #2e3c56",
                         style_margin="14px 0"))
        for i in range(len(scores)):
            parts.append(Div(
                Span(f"{CATEGORY_NAMES[i]}: ",
                     style_color="#f5c451",
                     style_font_weight="bold"),
                Span(f"{scores[i]}/10",
                     style_color="#eef2f8"),
                style_margin="4px 0"
            ))
        parts.append(Div(style_border_top="1px solid #2e3c56",
                         style_margin="14px 0"))
        parts.append(Div(
            Span("★ Biggest Strength: ",
                 style_color="#4cd964",
                 style_font_weight="bold"),
            Span(f"{CATEGORY_NAMES[best]} ({scores[best]}/10)")
        ))
        parts.append(Div(
            Span("▼ Main Weakness: ",
                 style_color="#ff5c5c",
                 style_font_weight="bold"),
            Span(f"{CATEGORY_NAMES[worst]} ({scores[worst]}/10)"),
            style_margin="4px 0 0 0"
        ))
    return Div(*parts,
               classes="movie-card",
               style_background_color="#192338",
               style_border=f"2px solid {accent}",
               style_border_left=f"6px solid {accent}",
               style_border_radius="16px",
               style_padding="20px 22px",
               style_margin="18px auto",
               style_max_width="560px",
               style_box_shadow="0 10px 28px rgba(0,0,0,0.32)")


def build_rate_page(state: State, title: str) -> Page:
    """Return a polished, grouped rating form."""
    return Page(state, [
        Div(
            Div("✦  THE FILM JOURNAL  ✦",
                style_font_size="12px",
                style_font_weight="bold",
                style_letter_spacing="3px",
                style_text_align="center",
                style_color="#f5c451"),
            Header("Rate a Movie"),
            Div("Give every part of the movie a score. Your overall rating "
                "will be calculated automatically.",
                style_text_align="center",
                style_color="#dce4f1",
                style_font_size="16px",
                style_max_width="560px",
                style_margin="0 auto"),
            style_background_color="#192338",
            style_border="1px solid #f5c451",
            style_border_radius="18px",
            style_padding="24px 22px",
            style_margin="12px auto 22px auto",
            style_max_width="680px"
        ),
        Div(
            Div("01  /  MOVIE DETAILS",
                style_font_size="13px",
                style_font_weight="bold",
                style_letter_spacing="2px",
                style_color="#f5c451",
                style_margin="0 0 12px 0"),
            Div("Movie title", style_font_weight="bold",
                style_color="#f5c451", style_margin="8px 0 4px 0"),
            TextBox("title", title),
            Div("Genre", style_font_weight="bold",
                style_color="#f5c451", style_margin="12px 0 4px 0"),
            SelectBox("genre", GENRES, "Action"),
            Div("Runtime in minutes  ·  optional",
                style_font_weight="bold",
                style_color="#f5c451", style_margin="12px 0 4px 0"),
            TextBox("length", ""),
            style_background_color="#192338",
            style_border="1px solid #3a4962",
            style_border_radius="16px",
            style_padding="20px 22px",
            style_margin="12px auto",
            style_max_width="680px"
        ),
        Div(
            Div("02  /  YOUR SCORES",
                style_font_size="13px",
                style_font_weight="bold",
                style_letter_spacing="2px",
                style_color="#f5c451",
                style_margin="0 0 6px 0"),
            Div("Use the scale from 1 (poor) to 10 (masterpiece).",
                style_color="#cbd5e4",
                style_margin="0 0 14px 0"),
            Div(
                Div("STORY", style_font_size="12px",
                    style_font_weight="bold", style_letter_spacing="1.5px",
                    style_color="#f5c451", style_margin="0 0 6px 0"),
                SelectBox("story", SCORES, SCORES[0]),
                style_background_color="#202d44",
                style_border_left="3px solid #f5c451",
                style_border_radius="10px",
                style_padding="12px",
                style_margin="8px 0"
            ),
            Div(
                Div("ACTING", style_font_size="12px",
                    style_font_weight="bold", style_letter_spacing="1.5px",
                    style_color="#f5c451", style_margin="0 0 6px 0"),
                SelectBox("acting", SCORES, SCORES[0]),
                style_background_color="#202d44",
                style_border_left="3px solid #f5c451",
                style_border_radius="10px",
                style_padding="12px",
                style_margin="8px 0"
            ),
            Div(
                Div("VISUALS", style_font_size="12px",
                    style_font_weight="bold", style_letter_spacing="1.5px",
                    style_color="#f5c451", style_margin="0 0 6px 0"),
                SelectBox("visuals", SCORES, SCORES[0]),
                style_background_color="#202d44",
                style_border_left="3px solid #f5c451",
                style_border_radius="10px",
                style_padding="12px",
                style_margin="8px 0"
            ),
            Div(
                Div("SOUND", style_font_size="12px",
                    style_font_weight="bold", style_letter_spacing="1.5px",
                    style_color="#f5c451", style_margin="0 0 6px 0"),
                SelectBox("sound", SCORES, SCORES[0]),
                style_background_color="#202d44",
                style_border_left="3px solid #f5c451",
                style_border_radius="10px",
                style_padding="12px",
                style_margin="8px 0"
            ),
            Div(
                Div("PACING", style_font_size="12px",
                    style_font_weight="bold", style_letter_spacing="1.5px",
                    style_color="#f5c451", style_margin="0 0 6px 0"),
                SelectBox("pacing", SCORES, SCORES[0]),
                style_background_color="#202d44",
                style_border_left="3px solid #f5c451",
                style_border_radius="10px",
                style_padding="12px",
                style_margin="8px 0"
            ),
            Div(
                Div("ENJOYMENT", style_font_size="12px",
                    style_font_weight="bold", style_letter_spacing="1.5px",
                    style_color="#f5c451", style_margin="0 0 6px 0"),
                SelectBox("enjoyment", SCORES, SCORES[0]),
                style_background_color="#202d44",
                style_border_left="3px solid #f5c451",
                style_border_radius="10px",
                style_padding="12px",
                style_margin="8px 0"
            ),
            style_background_color="#192338",
            style_border="1px solid #3a4962",
            style_border_radius="16px",
            style_padding="20px 22px",
            style_margin="12px auto",
            style_max_width="680px"
        ),
        Div(
            Button("✦  Submit Rating", submit_rating,
                   style_font_size="18px",
                   style_padding="15px 30px"),
            Button("Back Home", home),
            style_text_align="center",
            style_margin="20px auto 8px auto"
        ),
    ])


# Routes
@route
def index(state: State) -> Page:
    """Start page: Drafter always begins on 'index', so show home."""
    return home(state)


@route
def home(state: State) -> Page:
    """Home page with buttons to the main parts of the site."""
    avg_text = f"{state.average_rating}/10" if len(state.movies) > 0 else "—"
    return Page(state, [
        Div(
            Div("✦  YOUR PERSONAL FILM JOURNAL  ✦",
                style_font_size="12px", style_font_weight="bold",
                style_letter_spacing="3px", style_text_align="center",
                style_color="#f5c451"),
            Header("Movie Rater"),
            Div("Rate the story. Judge the performances. Remember the films.",
                style_font_size="17px", style_text_align="center",
                style_color="#dce4f1",
                style_max_width="560px", style_margin="0 auto 20px auto"),
            # Live mini-marquee bar
            Div(
                Div(
                    Div("RATED", style_font_size="11px",
                        style_letter_spacing="1.5px", style_color="#f5c451",
                        style_font_weight="bold"),
                    Div(str(len(state.movies)), style_font_size="22px",
                        style_font_weight="bold", style_color="#ffffff"),
                    style_flex="1", style_text_align="center"
                ),
                Div(
                    Div("AVG SCORE", style_font_size="11px",
                        style_letter_spacing="1.5px", style_color="#f5c451",
                        style_font_weight="bold"),
                    Div(avg_text, style_font_size="22px",
                        style_font_weight="bold", style_color="#ffffff"),
                    style_flex="1", style_text_align="center",
                    style_border_left="1px solid #344158",
                    style_border_right="1px solid #344158"
                ),
                Div(
                    Div("WATCHLIST", style_font_size="11px",
                        style_letter_spacing="1.5px", style_color="#f5c451",
                        style_font_weight="bold"),
                    Div(str(len(state.watchlist)), style_font_size="22px",
                        style_font_weight="bold", style_color="#ffffff"),
                    style_flex="1", style_text_align="center"
                ),
                style_display="flex",
                style_background_color="#121a2b",
                style_border="1px solid #344158",
                style_border_radius="12px",
                style_padding="12px 8px",
                style_max_width="460px",
                style_margin="0 auto"
            ),
            style_background_color="#192338",
            style_border="1px solid #f5c451",
            style_border_radius="20px",
            style_padding="30px 22px",
            style_margin="18px auto",
            style_max_width="680px",
            style_box_shadow="0 12px 32px rgba(0, 0, 0, 0.35)"
        ),
        Div(
            Button("🎬  Rate a Movie", rate_movie,
                   style_font_size="20px", style_padding="16px 34px"),
            style_text_align="center",
            style_margin="18px auto"
        ),
        Div(
            Button("Rated Movies", movie_list),
            Button("My Watchlist", watchlist),
            Button("View Stats", stats),
            style_text_align="center",
            style_background_color="#192338",
            style_border="1px solid #344158",
            style_border_radius="14px",
            style_padding="16px",
            style_margin="12px auto",
            style_max_width="680px"
        ),
    ])


@route
def rate_movie(state: State) -> Page:
    """Form page where the user enters a title, genre, and six scores."""
    return build_rate_page(state, "")


@route
def rate_from_watchlist(state: State, selected_title: str) -> Page:
    """Open the rating form with the chosen watchlist title filled in."""
    return build_rate_page(state, selected_title)


@route
def submit_rating(state: State, title: str, genre: str, length: str,
                  story: str, acting: str, visuals: str,
                  sound: str, pacing: str, enjoyment: str) -> Page:
    """Save the new movie, update the stats, and show the result page."""
    if title.strip() == "":
        return Page(state, [
            Header("Oops!"),
            Div("Please enter a movie title.", style_text_align="center"),
            LineBreak(),
            Div(Button("Back to Rating Form", rate_movie),
                style_text_align="center"),
        ])

    if contains_title(get_movie_titles(state.movies), title):
        return Page(state, [
            Header("Oops!"),
            Div(f"You already rated {title.strip()}. Delete the old rating "
                "on the Rated Movies page if you want to rate it again.",
                style_text_align="center"),
            LineBreak(),
            Div(
                Button("Back to Rating Form", rate_movie),
                Button("View Rated Movies", movie_list),
                style_text_align="center"
            ),
        ])

    minutes = parse_length(length)
    if minutes == -1:
        return Page(state, [
            Header("Oops!"),
            Div("Length must be a whole number of minutes, like 120.",
                style_text_align="center"),
            LineBreak(),
            Div(Button("Back to Rating Form", rate_movie),
                style_text_align="center"),
        ])

    # SelectBox answers are text, so turn them into integers
    scores = [int(story), int(acting), int(visuals),
              int(sound), int(pacing), int(enjoyment)]
    overall = calculate_overall(scores)

    new_movie = Movie(title.strip(), genre, overall, get_verdict(overall),
                      scores[0], scores[1], scores[2],
                      scores[3], scores[4], scores[5],
                      minutes)
    state.movies.append(new_movie)
    state.average_rating = calculate_average(state.movies)
    state.top_movie = find_top_title(state.movies)
    # If it was on the watchlist, it has now been watched
    state.watchlist = without_title(state.watchlist, new_movie.title)
    return result(state)


@route
def result(state: State) -> Page:
    """Show the overall rating, verdict, and scores of the latest movie."""
    return Page(state, [
        Div("✦  FINAL SCORE  ✦",
            style_font_size="12px", style_font_weight="bold",
            style_letter_spacing="3px", style_text_align="center",
            style_color="#f5c451"),
        Header("Result"),
        build_movie_card(state.movies[-1], True),
        LineBreak(),
        Div(
            Button("Rate Another", rate_movie),
            Button("Rated Movies", movie_list),
            Button("Back Home", home),
            style_text_align="center"
        ),
    ])


@route
def movie_list(state: State) -> Page:
    """Show every movie that matches the filter and sort, as cards."""
    content = [
        Div("✦  ARCHIVE  ✦",
            style_font_size="12px", style_font_weight="bold",
            style_letter_spacing="3px", style_text_align="center",
            style_color="#f5c451"),
        Header("Rated Movies"),
        Div(
            Div("Filter by genre:", style_color="#f5c451",
                style_font_weight="bold"),
            SelectBox("filter_genre", ["All"] + GENRES, state.filter_genre),
            Button("Apply Filter", set_filter),
            LineBreak(),
            Div("Sort by:", style_color="#f5c451",
                style_font_weight="bold", style_margin="10px 0 0 0"),
            SelectBox("sort_by", SORT_OPTIONS, state.sort_by),
            Button("Apply Sort", set_sort),
            style_background_color="#192338",
            style_border="1px solid #344158",
            style_border_radius="14px",
            style_padding="18px",
            style_max_width="560px",
            style_margin="0 auto 18px auto"
        ),
    ]

    movies = get_visible_movies(state)
    titles = get_visible_titles(state)
    if len(movies) == 0:
        content.append(Div("No movies to show yet.",
                           style_text_align="center",
                           style_color="#a9b7cc",
                           style_margin="20px 0"))
    else:
        for movie in movies:
            content.append(build_movie_card(movie, False))
        content.append(
            Div(
                Div("Inspect or remove a movie:",
                    style_color="#f5c451",
                    style_font_weight="bold",
                    style_margin="0 0 6px 0"),
                SelectBox("title", titles, titles[0]),
                Button("View Score Breakdown", view_movie),
                Button("Delete Movie", delete_movie),
                style_background_color="#192338",
                style_border="1px solid #344158",
                style_border_radius="14px",
                style_padding="18px",
                style_max_width="560px",
                style_margin="18px auto"
            )
        )

    content.append(Div(Button("Back Home", home), style_text_align="center"))
    return Page(state, content)


@route
def set_filter(state: State, filter_genre: str) -> Page:
    """Save the chosen genre filter and show the movie list again."""
    state.filter_genre = filter_genre
    return movie_list(state)


@route
def set_sort(state: State, sort_by: str) -> Page:
    """Save the chosen sort order and show the movie list again."""
    state.sort_by = sort_by
    return movie_list(state)


@route
def view_movie(state: State, title: str) -> Page:
    """Show the full six-category breakdown for one rated movie."""
    position = find_movie_index(state.movies, title)
    if position == -1:
        return movie_list(state)
    return Page(state, [
        Div("✦  CRITIQUE  ✦",
            style_font_size="12px", style_font_weight="bold",
            style_letter_spacing="3px", style_text_align="center",
            style_color="#f5c451"),
        Header("Score Breakdown"),
        build_movie_card(state.movies[position], True),
        LineBreak(),
        Div(
            Button("Back to List", movie_list),
            Button("Back Home", home),
            style_text_align="center"
        ),
    ])


@route
def delete_movie(state: State, title: str) -> Page:
    """Delete the movie with this title and update the stats."""
    position = find_movie_index(state.movies, title)
    if position != -1:
        state.movies.pop(position)
    state.average_rating = calculate_average(state.movies)
    state.top_movie = find_top_title(state.movies)
    return movie_list(state)


@route
def watchlist(state: State) -> Page:
    """Show movies the user wants to watch later, with add and remove."""
    content = [
        Div("✦  UP NEXT  ✦",
            style_font_size="12px", style_font_weight="bold",
            style_letter_spacing="3px", style_text_align="center",
            style_color="#f5c451"),
        Header("My Watchlist")
    ]
    if len(state.watchlist) == 0:
        content.append(Div("Nothing on your watchlist yet.",
                           style_text_align="center",
                           style_color="#a9b7cc",
                           style_margin="16px 0"))
    else:
        for title in state.watchlist:
            content.append(Div(
                Span("🎬  ", style_color="#f5c451"),
                Span(title, style_color="#f5c451", style_font_weight="bold"),
                classes="movie-card",
                style_background_color="#192338",
                style_border="1px solid #344158",
                style_border_left="6px solid #f5c451",
                style_padding="14px 18px",
                style_margin="10px auto",
                style_max_width="560px",
                style_border_radius="10px",
                style_font_size="20px"))
        content.append(
            Div(
                Div("Pick a movie from your watchlist:",
                    style_color="#f5c451", style_font_weight="bold",
                    style_margin="0 0 6px 0"),
                SelectBox("selected_title", state.watchlist,
                          state.watchlist[0]),
                Button("Rate This Movie", rate_from_watchlist),
                Button("Remove", remove_from_watchlist),
                style_background_color="#192338",
                style_border="1px solid #344158",
                style_border_radius="14px",
                style_padding="18px",
                style_max_width="560px",
                style_margin="16px auto"
            )
        )
    content.append(
        Div(
            Div("Add a movie to watch later:",
                style_color="#f5c451", style_font_weight="bold",
                style_margin="0 0 6px 0"),
            TextBox("new_title", ""),
            Button("+ Add to Watchlist", add_to_watchlist),
            style_background_color="#192338",
            style_border="1px solid #344158",
            style_border_radius="14px",
            style_padding="18px",
            style_max_width="560px",
            style_margin="16px auto"
        )
    )
    content.append(Div(Button("Back Home", home), style_text_align="center"))
    return Page(state, content)


@route
def add_to_watchlist(state: State, new_title: str) -> Page:
    """Add a title to the watchlist (ignores blanks and duplicates)."""
    clean = new_title.strip()
    if clean != "" and not contains_title(state.watchlist, clean):
        state.watchlist.append(clean)
    return watchlist(state)


@route
def remove_from_watchlist(state: State, selected_title: str) -> Page:
    """Remove a title from the watchlist."""
    state.watchlist = without_title(state.watchlist, selected_title)
    return watchlist(state)


def build_ratings_histogram(movies: list[Movie]) -> Div:
    """Return a Letterboxd-style bar graph of how many movies got each rating."""
    counts = count_rating_buckets(movies)
    biggest = max(counts)
    bars = []
    for count in counts:
        bars.append(Div("\u00a0",
                        style_flex="1",
                        style_height=f"{bar_height(count, biggest)}px",
                        style_font_size="1px",
                        style_overflow="hidden",
                        style_background_color="#f5c451",
                        style_border_radius="3px 3px 0 0"))
    return Div(
        Div("RATINGS DISTRIBUTION", style_font_size="14px",
            style_letter_spacing="2px", style_font_weight="bold",
            style_color="#f5c451", style_text_align="center",
            style_margin="0 0 12px 0"),
        Div(*bars,
            style_display="flex",
            style_align_items="flex-end",
            style_gap="4px",
            style_height=f"{CHART_HEIGHT}px",
            style_border_bottom="1px solid #f5c451"),
        Div(Div("1★", style_color="#f5c451", style_font_weight="bold"),
            Div("10★", style_color="#f5c451", style_font_weight="bold"),
            style_display="flex",
            style_justify_content="space-between",
            style_margin="6px 0 0 0"),
        style_background_color="#192338",
        style_border="2px solid #f5c451",
        style_border_radius="12px",
        style_padding="16px 18px",
        style_margin="14px auto",
        style_max_width="420px")


def stat_card(label: str, value: str) -> Div:
    """Return one stat as a card: small label on top, big value below."""
    return Div(
        Div(label, style_font_size="13px", style_letter_spacing="2px",
            style_font_weight="bold", style_color="#f5c451"),
        Header(value, 2),
        style_background_color="#192338",
        style_border="1px solid #344158",
        style_border_left="4px solid #f5c451",
        style_border_radius="14px",
        style_padding="18px 20px",
        style_margin="14px auto",
        style_max_width="520px",
        style_text_align="center")


@route
def stats(state: State) -> Page:
    """Show total movies, a ratings histogram, top movie, and best genre."""
    return Page(state, [
        Div("✦  ANALYTICS  ✦",
            style_font_size="12px", style_font_weight="bold",
            style_letter_spacing="3px", style_text_align="center",
            style_color="#f5c451"),
        Header("Stats"),
        stat_card("MOVIES RATED", str(len(state.movies))),
        build_ratings_histogram(state.movies),
        stat_card("TOP-RATED MOVIE", state.top_movie),
        stat_card("BEST GENRE (AVERAGE)", best_genre_text(state.movies)),
        stat_card("ON YOUR WATCHLIST", str(len(state.watchlist))),
        LineBreak(),
        Div(Button("Back Home", home), style_text_align="center"),
    ])


# Unit tests
def make_state() -> State:
    """Return a fresh, empty State for testing."""
    return State([], "All", 0.0, "None yet", [], "Newest")


def make_movie(title: str, genre: str, rating: float) -> Movie:
    """Return a Movie with every score set to 5, for testing."""
    return Movie(title, genre, rating, get_verdict(rating),
                 5, 5, 5, 5, 5, 5, 0)


def test_helpers() -> None:
    """Test the helper functions."""
    assert_equal(get_verdict(9.0), "Must Watch")
    assert_equal(get_verdict(7.0), "Decent")
    assert_equal(get_verdict(3.0), "Skip It")
    assert_equal(calculate_overall([10, 10, 10, 10, 10, 10]), 10.0)
    assert_equal(calculate_overall([1, 2, 3, 4, 5, 6]), 3.5)
    assert_equal(calculate_average([]), 0.0)
    two_movies = [make_movie("A", "Action", 10.0),
                  make_movie("B", "Drama", 5.0)]
    assert_equal(calculate_average(two_movies), 7.5)
    assert_equal(find_top_title([]), "None yet")
    assert_equal(find_top_title(two_movies), "A")
    assert_equal(movie_matches_filter(two_movies[0], "All"), True)
    assert_equal(movie_matches_filter(two_movies[0], "Action"), True)
    assert_equal(movie_matches_filter(two_movies[0], "Drama"), False)
    assert_equal(find_best_index([3, 9, 1, 4, 4, 4]), 1)
    assert_equal(find_worst_index([3, 9, 1, 4, 4, 4]), 2)
    assert_equal(build_score_lines(two_movies[0])[0], "Story: 5/10")
    assert_equal(parse_length(""), 0)
    assert_equal(parse_length(" 120 "), 120)
    assert_equal(parse_length("abc"), -1)
    assert_equal(format_length(135), "2h 15m")
    assert_equal(format_length(0), "Not given")


def test_routes() -> None:
    """Test each route (checks the state or that a Page comes back)."""
    state = make_state()
    assert_equal(isinstance(index(state), Page), True)
    assert_equal(isinstance(home(state), Page), True)
    assert_equal(isinstance(rate_movie(state), Page), True)
    assert_equal(isinstance(stats(state), Page), True)
    assert_equal(isinstance(movie_list(state), Page), True)
    assert_equal(isinstance(watchlist(state), Page), True)

    # submit_rating with an empty title should not add a movie
    submit_rating(state, "  ", "Action", "",
                  "5", "5", "5", "5", "5", "5")
    assert_equal(len(state.movies), 0)

    # submit_rating with a bad length should not add a movie
    submit_rating(state, "Dune", "Sci-Fi", "abc",
                  "5", "5", "5", "5", "5", "5")
    assert_equal(len(state.movies), 0)

    # submit_rating with a real title adds a movie and updates stats
    page = submit_rating(state, "Dune", "Sci-Fi", "155",
                         "10", "10", "10", "10", "10", "10")
    assert_equal(isinstance(page, Page), True)
    assert_equal(len(state.movies), 1)
    assert_equal(state.movies[0].verdict, "Must Watch")
    assert_equal(state.movies[0].length, 155)
    assert_equal(state.average_rating, 10.0)
    assert_equal(state.top_movie, "Dune")

    # result shows the latest movie
    assert_equal(isinstance(result(state), Page), True)

    # set_filter changes the filter
    set_filter(state, "Comedy")
    assert_equal(state.filter_genre, "Comedy")

    # delete_movie removes the movie and resets the stats
    delete_movie(state, "Dune")
    assert_equal(len(state.movies), 0)
    assert_equal(state.average_rating, 0.0)
    assert_equal(state.top_movie, "None yet")

    # watchlist: add, ignore duplicate and blank, remove
    add_to_watchlist(state, "Alien")
    add_to_watchlist(state, "Alien")
    add_to_watchlist(state, "   ")
    assert_equal(state.watchlist, ["Alien"])
    remove_from_watchlist(state, "Alien")
    assert_equal(state.watchlist, [])

    # rating a watchlist movie removes it from the watchlist
    add_to_watchlist(state, "Up")
    submit_rating(state, "Up", "Comedy", "",
                  "8", "8", "8", "8", "8", "8")
    assert_equal(state.watchlist, [])


def test_new_helpers() -> None:
    """Test the helpers for titles, sorting, colors, and best genre."""
    assert_equal(contains_title(["Dune", "Up"], "dune"), True)
    assert_equal(contains_title(["Dune", "Up"], "  UP "), True)
    assert_equal(contains_title(["Dune"], "Alien"), False)
    assert_equal(contains_title([], "Dune"), False)
    assert_equal(without_title(["Dune", "Up"], "dUNE"), ["Up"])
    assert_equal(without_title(["Dune"], "Alien"), ["Dune"])

    movies = [make_movie("A", "Action", 5.0),
              make_movie("B", "Drama", 9.0),
              make_movie("C", "Drama", 7.0)]
    assert_equal(get_movie_titles(movies), ["A", "B", "C"])
    assert_equal(find_movie_index(movies, "b"), 1)
    assert_equal(find_movie_index(movies, "Z"), -1)
    assert_equal(get_movie_titles(sort_movies(movies, "Newest")),
                 ["C", "B", "A"])
    assert_equal(get_movie_titles(sort_movies(movies, "Highest Rated")),
                 ["B", "C", "A"])
    assert_equal(get_movie_titles(movies), ["A", "B", "C"])

    state = make_state()
    state.movies = movies
    state.sort_by = "Highest Rated"
    state.filter_genre = "Drama"
    assert_equal(get_visible_titles(state), ["B", "C"])

    assert_equal(verdict_color("Must Watch"), "#4cd964")
    assert_equal(verdict_color("Decent"), "#f5c451")
    assert_equal(verdict_color("Skip It"), "#ff5c5c")

    assert_equal(best_genre_text([]), "None yet")
    assert_equal(best_genre_text(movies), "Drama (8.0/10)")
    tied = [make_movie("P", "Comedy", 8.0), make_movie("Q", "Action", 8.0)]
    assert_equal(best_genre_text(tied), "Action (8.0/10)")


def test_new_routes() -> None:
    """Test duplicates, capitalization, sorting, and the new pages."""
    state = make_state()
    submit_rating(state, "Dune", "Sci-Fi", "", "7", "7", "7", "7", "7", "7")
    submit_rating(state, "dune", "Sci-Fi", "", "9", "9", "9", "9", "9", "9")
    assert_equal(len(state.movies), 1)
    assert_equal(state.movies[0].overall_rating, 7.0)

    add_to_watchlist(state, "alien")
    add_to_watchlist(state, "ALIEN")
    assert_equal(state.watchlist, ["alien"])
    submit_rating(state, "Alien", "Horror", "", "9", "9", "9", "9", "9", "9")
    assert_equal(state.watchlist, [])
    assert_equal(len(state.movies), 2)

    add_to_watchlist(state, "up")
    remove_from_watchlist(state, "UP")
    assert_equal(state.watchlist, [])

    add_to_watchlist(state, "Up")
    assert_equal(isinstance(rate_from_watchlist(state, "Up"), Page), True)
    assert_equal(isinstance(watchlist(state), Page), True)

    set_sort(state, "Highest Rated")
    assert_equal(state.sort_by, "Highest Rated")
    assert_equal(get_visible_titles(state), ["Alien", "Dune"])
    set_sort(state, "Newest")
    assert_equal(get_visible_titles(state), ["Alien", "Dune"])
    assert_equal(isinstance(movie_list(state), Page), True)
    assert_equal(isinstance(view_movie(state, "Dune"), Page), True)
    assert_equal(isinstance(view_movie(state, "Nope"), Page), True)
    assert_equal(isinstance(result(state), Page), True)
    assert_equal(isinstance(stats(state), Page), True)
    assert_equal(best_genre_text(state.movies), "Horror (9.0/10)")


def test_rating_buckets() -> None:
    """Test the histogram helpers and the stats page."""
    assert_equal(count_rating_buckets([]), [0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
    movies = [make_movie("A", "Action", 1.0),
              make_movie("B", "Drama", 7.5),
              make_movie("C", "Drama", 7.4),
              make_movie("D", "Drama", 6.5),
              make_movie("E", "Drama", 10.0),
              make_movie("F", "Drama", 10.0)]
    # 7.5 rounds up to 8, 7.4 to 7, 6.5 to 7
    assert_equal(count_rating_buckets(movies),
                 [1, 0, 0, 0, 0, 0, 2, 1, 0, 2])
    assert_equal(sum(count_rating_buckets(movies)), len(movies))
    assert_equal(bar_height(0, 5), MIN_BAR_HEIGHT)
    assert_equal(bar_height(0, 0), MIN_BAR_HEIGHT)
    assert_equal(bar_height(5, 5), CHART_HEIGHT)
    assert_equal(bar_height(1, 2), 50)
    assert_equal(bar_height(1, 1000), MIN_BAR_HEIGHT)
    assert_equal(isinstance(build_ratings_histogram([]), Div), True)
    assert_equal(isinstance(build_ratings_histogram(movies), Div), True)
    state = make_state()
    assert_equal(isinstance(stats(state), Page), True)
    state.movies = movies
    assert_equal(isinstance(stats(state), Page), True)


def run_tests() -> None:
    """Run all unit tests."""
    test_helpers()
    test_routes()
    test_new_helpers()
    test_new_routes()
    test_rating_buckets()


run_tests()

# Start the site
start_server(State([], "All", 0.0, "None yet", [], "Newest"))
