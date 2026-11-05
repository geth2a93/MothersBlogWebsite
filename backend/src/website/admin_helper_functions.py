from flask import current_app
from werkzeug.utils import secure_filename
from .helper_functions import *
import os
from .models import *
from .functions import *
from bs4 import BeautifulSoup

def url_check(media_content_url, url_content_type):
    url = media_content_url.lower()
    valid_urls = {
        "youtube": ["youtube.com"],
        "instagram": ["instagram.com"],
        "facebook": ["facebook.com"],
        "threads": ["threads.com"],
        "x.com": ["x.com", "twitter.com"]
    }

    return any(site in url for site in valid_urls[url_content_type])

def strip_html(html):
    return BeautifulSoup(html or "", "html.parser").get_text(" ", strip=True)

def generate_unique_slug(model, text):
    text = strip_html(text)
    base_slug = slugify(text)
    slug = base_slug
    counter = 1

    while model.query.filter_by(slug=slug).first():
        slug = f"{base_slug}-{counter}"
        counter += 1

    return slug

def upload_image(file, folder, filename):   
    filename = secure_filename(file.filename)
    upload_folder = os.path.join(current_app.config["UPLOAD_FOLDER"], folder)
    os.makedirs(upload_folder, exist_ok=True)

    filepath = os.path.join(upload_folder, filename)
    file.save(filepath)

    url = f"/uploads/{folder}/{filename}"
    return url, None

def parse_ownership(data):
    ownership = data.get("ownership", "true").lower() == "true"

    if ownership:
        return True, None, None
    
    name = data.get("name_of_owner")
    if not name:
        return None, None, "Missing owner name"

    return False, name, None

def validate_image(file):
    if not file or not file.filename:
        return jsonify({"error": "Image not uploaded"}), 400

    extension = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""

    if extension not in current_app.config["UPLOAD_EXTENSIONS"]:
        return jsonify({
            "error": "Needs to be PNG, JPG, JPEG, or WEBP"
        }), 400

    file.seek(0, 2)
    file_size = file.tell()
    file.seek(0)

    if file_size > current_app.config["MAX_IMAGE_SIZE"]:
        return jsonify({
            "error": "Image must be smaller than 10 MB."
        }), 400

    return None