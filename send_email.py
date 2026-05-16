"""
Part 4: Send Newsletter via Email
Sends the generated articles as a nicely formatted email newsletter with EPUB attachment.
"""

import os
import smtplib
import markdown
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from dotenv import load_dotenv
from ebooklib import epub
from logger_config import logger

# Load your credentials
load_dotenv()
GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")


def create_epub(articles):
    """
    Create an EPUB ebook from the articles for reading on mobile devices.
    Returns the path to the generated EPUB file.
    """
    today = datetime.now().strftime("%B %d, %Y")
    filename = f"youtube_digest_{datetime.now().strftime('%Y%m%d')}.epub"
    filepath = os.path.join(os.path.dirname(__file__), filename)

    # Create the ebook
    book = epub.EpubBook()

    # Set metadata
    book.set_identifier(f"youtube-digest-{datetime.now().strftime('%Y%m%d%H%M%S')}")
    book.set_title(f"YouTube Digest - {today}")
    book.set_language("en")
    book.add_author("YouTube Newsletter Bot")

    # CSS for nice formatting on ebook readers
    style = """
    body {
        font-family: Georgia, serif;
        line-height: 1.6;
        padding: 1em;
    }
    h1 {
        font-size: 1.5em;
        margin-top: 1em;
        border-bottom: 1px solid #ccc;
        padding-bottom: 0.3em;
    }
    h2 {
        font-size: 1.3em;
        margin-top: 1em;
    }
    h3 {
        font-size: 1.1em;
    }
    .intro {
        background: #f5f5f5;
        padding: 1em;
        border-left: 3px solid #666;
        margin-bottom: 1.5em;
        font-size: 0.95em;
    }
    .watch-link {
        margin-top: 1.5em;
        padding: 0.5em;
        background: #f0f0f0;
        display: block;
    }
    """
    nav_css = epub.EpubItem(
        uid="style_nav",
        file_name="style/nav.css",
        media_type="text/css",
        content=style
    )
    book.add_item(nav_css)

    chapters = []

    # Create a chapter for each article
    for i, article in enumerate(articles):
        # Process Chinese version
        content_zh = article.get('article_zh', '')
        if isinstance(content_zh, list):
            content_zh = "\n\n".join(str(p) for p in content_zh)
        html_zh = markdown.markdown(content_zh)

        # Process English version
        content_en = article.get('article_en', '')
        if isinstance(content_en, list):
            content_en = "\n\n".join(str(p) for p in content_en)
        html_en = markdown.markdown(content_en)

        chapter_content = f"""
        <html>
        <head>
            <link rel="stylesheet" type="text/css" href="style/nav.css"/>
            <style>
                .lang-section {{ margin-bottom: 2em; }}
                .lang-label {{ 
                    font-weight: bold; 
                    color: #666; 
                    text-transform: uppercase; 
                    font-size: 0.8em;
                    border-bottom: 1px solid #eee;
                    margin-bottom: 1em;
                    display: block;
                }}
            </style>
        </head>
        <body>
            <div class="intro">
                <p><em>This article is based on the video "<strong>{article['title']}</strong>" from the YouTube channel <strong>{article['channel']}</strong>.</em></p>
            </div>
            
            <div class="lang-section">
                <span class="lang-label">中文版 / Chinese</span>
                {html_zh}
            </div>

            <hr/>

            <div class="lang-section">
                <span class="lang-label">English Version</span>
                {html_en}
            </div>

            <p class="watch-link">Watch the original video: {article['url']}</p>
        </body>
        </html>
        """

        chapter = epub.EpubHtml(
            title=article['title'][:50],
            file_name=f"chapter_{i+1}.xhtml",
            lang="en"
        )
        chapter.content = chapter_content
        chapter.add_item(nav_css)

        book.add_item(chapter)
        chapters.append(chapter)

    # Create table of contents
    book.toc = tuple(chapters)

    # Add navigation files
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    # Set the reading order
    book.spine = ["nav"] + chapters

    # Write the EPUB file
    epub.write_epub(filepath, book)

    print(f"  ✓ Created EPUB: {filename}")
    return filepath


def create_newsletter_html(articles):
    """
    Create a beautifully formatted HTML newsletter from the articles.
    Uses larger fonts for better readability.
    """
    today = datetime.now().strftime("%B %d, %Y")

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
                font-size: 18px;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f4f4f7;
                color: #1a1a1a;
            }}
            .header {{
                text-align: center;
                padding: 40px 0;
                background: linear-gradient(135deg, #1a1a1a 0%, #444 100%);
                color: white;
                border-radius: 10px 10px 0 0;
                margin-bottom: 0;
            }}
            .header h1 {{
                margin: 0;
                font-size: 32px;
                letter-spacing: 1px;
                font-weight: 800;
            }}
            .header p {{
                opacity: 0.8;
                font-size: 18px;
                margin: 10px 0 0 0;
            }}
            .container {{
                background: white;
                padding: 0;
                border-radius: 0 0 10px 10px;
                overflow: hidden;
                box-shadow: 0 4px 15px rgba(0,0,0,0.05);
            }}
            .article {{
                padding: 40px;
                border-bottom: 1px solid #eee;
            }}
            .article:last-child {{
                border-bottom: none;
            }}
            .article-intro {{
                background: #f8f9fa;
                padding: 15px 20px;
                border-radius: 6px;
                margin-bottom: 30px;
                font-size: 15px;
                color: #666;
                line-height: 1.5;
            }}
            .lang-toggle {{
                display: flex;
                gap: 10px;
                margin-bottom: 20px;
                padding-bottom: 10px;
                border-bottom: 2px solid #f0f0f0;
            }}
            .lang-badge {{
                font-size: 12px;
                font-weight: bold;
                padding: 4px 8px;
                background: #eee;
                border-radius: 4px;
                color: #666;
            }}
            .article-content {{
                line-height: 1.8;
            }}
            .article-content h1, .article-content h2 {{
                color: #000;
                margin-top: 35px;
            }}
            .zh-content {{
                margin-bottom: 40px;
                border-left: 4px solid #007aff;
                padding-left: 25px;
            }}
            .en-content {{
                color: #444;
                border-left: 4px solid #ff9500;
                padding-left: 25px;
            }}
            .watch-link {{
                display: inline-block;
                margin-top: 30px;
                padding: 12px 25px;
                background: #ff0000;
                color: white !important;
                text-decoration: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 16px;
            }}
            .footer {{
                text-align: center;
                color: #999;
                font-size: 14px;
                padding: 40px 20px;
            }}
            .epub-banner {{
                background: #007aff;
                color: white;
                text-align: center;
                padding: 12px;
                font-weight: bold;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>YOUTUBE BILINGUAL DIGEST</h1>
            <p>{today}</p>
        </div>
        <div class="epub-banner">
            📚 EPUB ebook attached - best for Kindle/Mobile reading
        </div>
        <div class="container">
    """

    for article in articles:
        # Convert both versions to HTML
        html_zh = markdown.markdown(article.get('article_zh', ''))
        html_en = markdown.markdown(article.get('article_en', ''))

        html += f"""
        <div class="article">
            <div class="article-intro">
                <em>Video: <strong>{article['title']}</strong> | Channel: <strong>{article['channel']}</strong></em>
            </div>
            
            <div class="article-content">
                <div class="zh-content">
                    <div class="lang-badge">中文版 / CHINESE</div>
                    {html_zh}
                </div>
                
                <div class="en-content">
                    <div class="lang-badge">ENGLISH VERSION</div>
                    {html_en}
                </div>
            </div>
            
            <a href="{article['url']}" class="watch-link">Watch Original Video</a>
        </div>
        """

    html += """
        </div>
        <div class="footer">
            Generated with ❤️ by YouTube Newsletter Bot
        </div>
    </body>
    </html>
    """

    return html


def save_newsletter_archive(html_content, epub_path, articles):
    """
    Save a copy of the newsletter for viewing in the archive.
    """
    newsletters_dir = os.path.join(os.path.dirname(__file__), "newsletters")
    os.makedirs(newsletters_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    date_display = datetime.now().strftime("%B %d, %Y")

    # Save HTML
    html_path = os.path.join(newsletters_dir, f"newsletter_{timestamp}.html")
    with open(html_path, "w") as f:
        f.write(html_content)

    # Copy EPUB
    import shutil
    epub_archive_path = os.path.join(newsletters_dir, f"newsletter_{timestamp}.epub")
    shutil.copy(epub_path, epub_archive_path)

    # Save metadata
    metadata = {
        "date": date_display,
        "timestamp": timestamp,
        "article_count": len(articles),
        "channels": [a["channel"] for a in articles],
        "titles": [a["title"] for a in articles],
        "html_file": f"newsletter_{timestamp}.html",
        "epub_file": f"newsletter_{timestamp}.epub"
    }

    metadata_path = os.path.join(newsletters_dir, f"newsletter_{timestamp}.json")
    import json
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"  ✓ Saved newsletter to archive")


def send_newsletter(articles, recipient_email=None):
    """
    Send the newsletter via Gmail with EPUB attachment.
    If no recipient specified, sends to yourself.
    """
    if not articles:
        print("No articles to send!")
        return False

    # Default to sending to yourself
    if recipient_email is None:
        recipient_email = GMAIL_ADDRESS

    print(f"\nPreparing newsletter for {recipient_email}...")

    # Create EPUB ebook
    print("  Creating EPUB ebook...")
    epub_path = create_epub(articles)

    # Create the email (mixed type for attachments)
    msg = MIMEMultipart("mixed")
    msg["Subject"] = f"Your YouTube Digest - {datetime.now().strftime('%B %d, %Y')}"
    msg["From"] = GMAIL_ADDRESS
    msg["To"] = recipient_email

    # Create the body part (alternative for text/html)
    body = MIMEMultipart("alternative")

    # Create HTML content
    html_content = create_newsletter_html(articles)

    # Create plain text version (simple fallback)
    text_content = "Your YouTube Bilingual Newsletter\n\n"
    text_content += "📚 EPUB ebook attached - open on your phone's ebook reader!\n\n"
    for article in articles:
        text_content += f"--- {article['channel']}: {article['title']} ---\n"
        text_content += f"【中文版】\n{article.get('article_zh', '')[:500]}...\n\n"
        text_content += f"【ENGLISH】\n{article.get('article_en', '')[:500]}...\n\n"
        text_content += f"Watch: {article['url']}\n\n"
        text_content += "="*30 + "\n\n"

    # Attach both text versions to body
    body.attach(MIMEText(text_content, "plain"))
    body.attach(MIMEText(html_content, "html"))

    # Add body to message
    msg.attach(body)

    # Attach EPUB file
    print("  Attaching EPUB file...")
    with open(epub_path, "rb") as attachment:
        part = MIMEBase("application", "epub+zip")
        part.set_payload(attachment.read())
        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f"attachment; filename={os.path.basename(epub_path)}"
        )
        msg.attach(part)

    try:
        # Connect to Gmail and send
        print("  Sending email...")
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
            server.sendmail(GMAIL_ADDRESS, recipient_email, msg.as_string())

        print("✓ Newsletter sent successfully with EPUB attachment!")

        # Save to archive before cleaning up
        save_newsletter_archive(html_content, epub_path, articles)

        # Clean up EPUB file
        os.remove(epub_path)

        return True

    except Exception as e:
        logger.error(f"✗ Failed to send email: {e}")
        return False


# Test it standalone
if __name__ == "__main__":
    # Test with mock articles that match the bilingual structure
    test_articles = [
        {
            "title": "The Power of Simplicity",
            "channel": "Antigravity Labs",
            "url": "https://youtube.com/watch?v=test",
            "article_en": "# The Power of Simplicity\n\nThis is a test article in English. It should appear in the newsletter and the EPUB.",
            "article_zh": "# 极简的力量\n\n这是一个中文测试文章。它应该出现在简报和 EPUB 中。"
        }
    ]

    print("\n🚀 Sending test bilingual newsletter...")
    # For testing, we don't want to save to archive or send real email
    # We just want to verify the article structure and EPUB generation
    def send_test():
        if not test_articles:
            return False
        
        recipient_email = GMAIL_ADDRESS
        print(f"  (Simulating send to {recipient_email})")
        
        # Create EPUB ebook
        epub_path = create_epub(test_articles)
        
        # Create HTML content
        html_content = create_newsletter_html(test_articles)
        
        print("  ✓ Test run - skipping archive and real SMTP send")
        
        # Clean up EPUB file
        if os.path.exists(epub_path):
            os.remove(epub_path)
            print("  ✓ Cleaned up test EPUB")
            
        return True

    success = send_test()
    if success:
        print("\n✅ Test run completed successfully!")
    else:
        print("\n❌ Test run failed.")
