import re
from flask import request
from werkzeug.utils import secure_filename
from .helper_functions import *
from .models import *
from .functions import *
from zoneinfo import ZoneInfo
from datetime import datetime
from bs4 import BeautifulSoup


def get_season(date): #for displaying meteorological northern hemi seasons - december 12 is fall, but admin/users expect winter
    seasons = ["Winter", "Spring", "Summer", "Fall"]
    return seasons[(date.month % 12) // 3]

def format_display_date(date):
    return f"{date.strftime('%B')} {date.day}, {date.year}"

def format_book_date(book, page_type):
    """
    Formats book date based on book date, display date status, and for different page types
    page type 1 is home page, type 2 is for book related pages 
    """

    has_isbn = bool(book.isbn or book.eisbn)
    today = datetime.now(ZoneInfo("America/New_York")).date()


    if not book.date:
        if page_type == 1: #home
            date_structured = "What I'm Working On"
        else: #all book specific pages
            date_structured = "My Current Project"

    elif not has_isbn and book.date <= today:
        date_structured = "Coming Soon"

    elif has_isbn and book.date <= today:
        if page_type == 2: #
            if book.date_displayed:
                date_structured = f"Published {book.date.strftime('%B')}, {book.date.year}"
            else:
                date_structured = "Backlist"
        else:
            date_structured = "Out Now"
            
    elif has_isbn and book.date > today:
        date_structured = f"Arriving {get_season(book.date)}, {book.date.year}"

    else: 
        date_structured = "My Current Project"

    return date_structured

def build_url(path): #restructures path from db so that it can displayed in frontend
    if not path:
        return None
    return request.url_root.rstrip("/") + "/" + path.lstrip("/")

def slugify(text): #modifies text to slug - removes special chars that cant appear in urls and allows titles to be more searchable
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "-", text)
    return text.strip("-")

def normalize_genre(genre_name): #genres stored in db as lowercase to match easier
    text = genre_name.strip().lower()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "-", text)
    return text.strip("-")


def display_genre(genre_name): #reverse of normalize genres, capitalizes
    if genre_name == "sci-fi":
        return "Sci-Fi"
    return genre_name.replace("-", " ").title()

def get_genres_for_menu():
    genres = Genre.query.order_by(Genre.genre).all()
    data = []
    for genre in genres:
        data.append ({
            "id": genre.id,
            "name": genre.genre,
            "display": display_genre(genre.genre)
        })
    return data

def truncate_html(html, max_length): #limits length of text for use in shortened synopsis for content cards
    if not html:
        return ""

    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text()

    if len(text) <= max_length:
        return html

    return text[:max_length] + "..."


