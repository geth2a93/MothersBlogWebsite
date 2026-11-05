from . import db
from .models import *
from .functions import *
from .admin_functions import *
from .helper_functions import *
from .admin_helper_functions import *

from flask import request, jsonify, Blueprint, current_app
from zoneinfo import ZoneInfo
from flask_login import login_required
from datetime import datetime, date
import os, json


def update_about_me(about):
    try:  
        content = request.form.get("content")
    
        if content:
            about.bio = content
    
        file = request.files.get("image")
        if file and file.filename:
            error_response = validate_image(file)
            if error_response:
                return error_response
            url, error = upload_image(file, "website_resources", file.filename)
            if error:
                current_app.logger.warning("About Me image upload failed: %s", error)
                return jsonify({"error": "File Upload Error"}), 400
            about.photo_url = url
    
        about.updated_at = datetime.now()
        db.session.commit()
    
        return jsonify({
            "message": "About Me updated"
        }), 200
        
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Failed to update About Me")
        return jsonify({"error": "Internal server error"}), 500


def update_website_settings(resources):
    try:
        file = request.files.get("image")
        image_type = request.form.get("image_type")

        if image_type not in ("logo", "banner"):
            return jsonify({"error": "Invalid image type."}), 400

        error_response = validate_image(file)
        if error_response:
            return error_response
        
        url, error = upload_image(file, "website_resources", file.filename)
        if error:
            return jsonify({"error": error}), 400
    
        if image_type == "logo":
            resources.logo_image_url = url
        else:
            resources.banner_image_url = url
    
        db.session.commit()

        return jsonify({
                 "message": "Image updated",
                 "image_url": build_url(url)
             }), 200

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Failed to update Website Resources")
        return jsonify({"error": "Internal server error"}), 500
    