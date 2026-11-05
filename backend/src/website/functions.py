from .models import *
from .helper_functions import *

from flask import jsonify, request

def get_home_latest_content():
    latest_book = Book.query.filter(Book.published == True).order_by(Book.publish_date.desc()).first_or_404()
    latest_blog = BlogPost.query.filter(BlogPost.published == True).order_by(BlogPost.blog_date.desc()).first_or_404()

    data = {
        "book": None,
        "blog": None
    }

    if latest_book:
        data["book"] = {
            "type": "book",
            "id": latest_book.id,
            "title": latest_book.title,
            "slug": latest_book.slug,
            "synopsis": truncate_html(latest_book.synopsis, 500),
            "genre_name": [display_genre(g.genre) for g in latest_book.genres],
            "image": build_url(latest_book.book_image_url),
            "displayed_date": format_book_date(latest_book, 1),
            "date_displayed": latest_book.publish_date_displayed
        }
    if latest_blog and latest_blog.title_media_content_type == "image":
        title_media=build_url(latest_blog.title_media_content_url)
    elif latest_blog and (latest_blog.title_media_content_type) in ["instagram", "facebook", "threads", "youtube"]:
        title_media=latest_blog.title_media_content_url
    else:
        title_media = None
    if latest_blog:
        blog_data = {
            "type": "blog",
            "id": latest_blog.id,
            "title": latest_blog.title,
            "slug": latest_blog.slug,
            "tags": [t.tag for t in latest_blog.tags],
            "displayed_date": format_display_date(latest_blog.blog_date),
            "title_media": title_media,
            "title_media_content_type": latest_blog.title_media_content_type,
        }

        if latest_blog.title_text_content:
            blog_data["preview_short"] = truncate_html( latest_blog.title_text_content, 500)

        data["blog"] = blog_data

    return data

def get_all_books(page, per_page=5):
    data = []
    pagination = Book.query.filter(Book.published == True).order_by(Book.publish_date.desc()).paginate(page=page, per_page=per_page, error_out=False)

    if pagination:
        for b in pagination.items:
            data.append({
                "id": b.id,
                "title": b.title,
                "genre_name": [display_genre(g.genre) for g in b.genres],
                "slug": b.slug,
                "synopsis": truncate_html(b.synopsis, 500),
                "book_image_url": build_url(b.book_image_url),
                "displayed_date": format_book_date(b, 2),
                "show_date": b.publish_date_displayed
            })

    return {
        "data": data,
        "has_next": pagination.has_next,
        "page": page
        }

def get_books_by_genre(genre, page, per_page=5):  # all books in the genre
    pagination = Book.query.join(Book.genres).filter(Genre.genre == genre, Book.published == True).order_by(Book.publish_date.desc()).paginate(page=page, per_page=per_page, error_out=False)

    data = []
    for b in pagination.items:
        data.append({
            "id": b.id,
            "title": b.title,
            "genre_name": [display_genre(g.genre) for g in b.genres],
            "slug": b.slug,            
            "synopsis": truncate_html(b.synopsis, 500),
            "book_image_url": build_url(b.book_image_url),  
            "displayed_date": format_book_date(b, 2),
            "show_date": b.publish_date_displayed
        })

    return {
        "data": data,
        "has_next": pagination.has_next,
        "page": page
        }

def get_books_by_title(slug, published):

    book = Book.query.filter_by(slug=slug, published = published).first_or_404()
    data = {
        "id": book.id,
        "slug": book.slug,
        "isbn": book.isbn,
        "eisbn": book.eisbn,
        "title": book.title,
        "genre_name": [display_genre(g.genre) for g in book.genres],
        "synopsis": book.synopsis,
        "book_image_url": build_url(book.book_image_url),
        "buy_links": [{ "url": l.url_of_link, "name": l.site_name} for l in book.buy_links],
        "reviews": [{"link_url": r.url_of_link, "name": r.reviewer_name, "title": r.review_title, "content": r.review_content, "rating": r.review_rating} for r in book.reviews],
        "date_added": book.publish_date.isoformat(),
        "displayed_date": format_book_date(book, 2),
        "show_date": book.publish_date_displayed,
        "awards": [{"award_url": build_url(a.url_of_award), "award_title": a.title_of_award} for a in book.awards],
    }
    return data

def get_blog_posts(page, per_page=5):
  
    pagination = BlogPost.query.filter(BlogPost.published == True).order_by(BlogPost.blog_date.desc()).paginate(page=page, per_page=per_page, error_out=False)

    posts = []
    for p in pagination.items:
        if p.title_media_content_type == "image":
            title_media = build_url(p.title_media_content_url)
        elif p.title_media_content_type in ["instagram", "facebook", "threads", "youtube"]:
            title_media = p.title_media_content_url
        else:
            title_media = None

        posts.append({
            "id": p.id,
            "slug": p.slug,
            "title": p.title,
            "preview": truncate_html(p.title_text_content, 500),
            "date": p.blog_date.isoformat(),
            "tags": [t.tag for t in p.tags],
            "title_media": title_media,
            "url_content_type": p.title_media_content_type,
            "ownership": p.title_media_ownership,
            "name_of_owner": p.title_media_owner_name,
        })
    

    return {
        "data": posts,
        "has_next": pagination.has_next,
        "page": page
    }

def get_blog_by_slug(slug):
    p = BlogPost.query.filter_by(slug=slug).first_or_404()
    if(p.title_media_content_type) == "image":
        title_media=build_url(p.title_media_content_url)
    elif(p.title_media_content_type) in ["instagram", "facebook", "threads", "youtube"]:
        title_media=p.title_media_content_url
    else:
        title_media = None
    #add urls for edit blogpost
    blocks = []
    for b in p.content_blocks:
        if(b.block_media_content_type) == "image":
            block_media_content_url=build_url(b.block_media_content_url)
        elif(b.block_media_content_type) in ["instagram", "facebook", "threads", "youtube"]:
            block_media_content_url=b.block_media_content_url
        else:
            block_media_content_url = None
        blocks.append({
            "block_content_url": b.block_media_content_url,#just used for edit otherwise ignore
            "blocktitle": b.title_of_block,
            "content": b.block_text_content,
            "media_content_url": block_media_content_url,
            "url_content_type": b.block_media_content_type,
            "alignment": b.alignment,
            "ownership": b.block_media_ownership,
            "name_of_owner": b.block_media_owner_name,
            "order": b.order
        })

    return {
        "id": p.id, 
        "titlemediaurl": p.title_media_content_url, #just used for edit otherwise ignore
        "title": p.title,
        "slug": p.slug,
        "preview": p.title_text_content,
        "title_media": title_media,
        "url_content_type": p.title_media_content_type,
        "tags": [t.tag for t in p.tags],
        "date_created": p.blog_date.isoformat(),
        "ownership": p.title_media_ownership,
        "name_of_owner": p.title_media_owner_name,
        "content_blocks": blocks,
    }

def get_teaching_resources_by_book(slug):
    t = TeachingResource.query.filter_by(slug=slug).first_or_404()
    b = t.book

    return {
        "book_title": t.book_title if t.book_title else None,
        "isbn": b.isbn if b and b.isbn else None,
        "word_list": t.word_list,
        "activities": t.activities,
        "questions": t.questions,
        "supplies": t.supplies,
        "objectives": t.objectives,
        "procedures": t.procedures,
        "video_links": [{"video_title": video.video_title,"video_link": video.video_link} for video in t.video_links],
        "book_links": [{ "book_link": bl.book_link, "book_title": bl.book_title} for bl in t.book_links]
    }

def get_teaching_resources():
    titles = TeachingResource.query.order_by(TeachingResource.id.asc()).all()
    data = []

    for t in titles:
        data.append({
            "title": t.book_title,
            "isbn": t.book.isbn if t.book else None,
            "slug": t.slug,
            "book_image_url": (build_url(t.book.book_image_url) if t.book and t.book.book_image_url else None),
        })

    return data

def get_videos(page, per_page=5):
    pagination = Videos.query.order_by(Videos.id.desc()).paginate(page=page, per_page=per_page, error_out=False)
    data = []
    if pagination:
        for v in pagination.items:
            data.append({
                "id": v.id if v.id else None,
                "title": v.title if v.title else None,
                "content": v.content  if v.content else None,
                "video_url": v.video_url,
                "video_url_type": v.video_url_type
            })
    
    return {
        "data": data,
        "has_next": pagination.has_next,
        "page": page
        }

def get_videos_by_id(id):
    video = Videos.query.filter_by(id=id).first_or_404()
    return{
            "id": video.id if video.id else None,
            "title": video.title if video.title else None,
            "content": video.content  if video.content else None,
            "video_url": video.video_url,
            "video_url_type": video.video_url_type
        }

def create_sub():
    try:
        data = request.get_json()
    
        if not data:
            return jsonify({"error": "Missing data"}), 400
    
        email = data.get("email", "").strip()
        name = data.get("name", "").strip()
    
        if not email:
            return jsonify({"error": "Email required"}), 400
    
        if len(email) > 50:
            return jsonify({"error": "Email address too long"}), 400
    
        if name and len(name) > 20:
            return jsonify({"error": "Name is too long"}), 400
    
        existing_subscriber = Subscribers.query.filter_by(email=email).first()
    
        if existing_subscriber:
            return jsonify({"error": "This email is already subscribed"}), 409
    
        subscriber = Subscribers(email=email, name=name if name else None)
    
        db.session.add(subscriber)
        db.session.commit()
    
        return jsonify({"message": "Successfully subscribed"}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


def site_map():
    base_url = "https://charlottebennardo.com"
    urls = [
        f"{base_url}/",
        f"{base_url}/about",
        f"{base_url}/books",
        f"{base_url}/blog",
        f"{base_url}/teaching-resources",
        f"{base_url}/videos"
    ]

    blogs = BlogPost.query.filter_by(published=True).all()
    for blog in blogs:
        urls.append(f"{base_url}/blog/{blog.slug}")

    books = Book.query.filter_by(published=True).all()
    for book in books:
        urls.append(f"{base_url}/books/title/{book.slug}")
    
    sitemap_xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    sitemap_xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    
    for url in urls:
        sitemap_xml += f"  <url>\n"
        sitemap_xml += f"    <loc>{url}</loc>\n"
        sitemap_xml += f"  </url>\n"
    
    sitemap_xml += "</urlset>"
    return sitemap_xml
