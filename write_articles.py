"""
Part 3: Transform Transcripts into Magazine Articles using Claude AI
Takes raw video transcripts and turns them into polished, readable articles.
"""

import os
import anthropic
from dotenv import load_dotenv

# Load your API key
load_dotenv()

# Check if using AIHubMix or direct Anthropic
ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL")
ANTHROPIC_AUTH_TOKEN = os.getenv("ANTHROPIC_AUTH_TOKEN")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5")

if ANTHROPIC_BASE_URL and ANTHROPIC_AUTH_TOKEN:
    # Use AIHubMix
    client = anthropic.Anthropic(
        base_url=ANTHROPIC_BASE_URL,
        api_key=ANTHROPIC_AUTH_TOKEN,
    )
    default_model = ANTHROPIC_MODEL
else:
    # Use direct Anthropic
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    default_model = "claude-sonnet-4-20250514"


def write_article(video):
    """
    Use Claude to transform a video transcript into a magazine-style article.
    """
    prompt = f"""你是一位资深杂志编辑。请将这段 YouTube 视频字幕改写成一篇优质的中文杂志文章。

视频标题: {video['title']}
频道: {video['channel']}
视频链接: {video['url']}

视频描述:
{video['description']}

字幕内容:
{video['transcript']}

---

改写要求：
- 使用视频标题和描述来纠正字幕中的错误，特别是人名、公司名或技术术语。描述中通常包含正确的拼写
- 用一个吸引人的标题开头（与原视频标题不同）
- 目标读者是充满好奇心、聪明但并非该领域专家的普通读者
- 文章要有吸引力、易读性强。遇到专业术语时要解释清楚。文字水平要对标《新潮周刊》或《三联生活周刊》
- 提炼关键洞见，特别是反直觉的观点、难忘的轶事和令人惊讶的发现。保留关键引述（清理语气词和字幕错误）
- 长度不固定，取决于原文长度和信息密度。写得让你自己满意就行，这应该是一篇让人想一口气读完的长文
- 不要写"在这个视频里"这类话——要写成独立文章，假设读者没看过视频、完全不了解背景。文章是用来替代视频观看的，不是辅助视频的

用清晰的 Markdown 格式输出文章。"""

    try:
        message = client.messages.create(
            model=default_model,
            max_tokens=8000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        # Handle response - could be TextBlock or ThinkingBlock
        for block in message.content:
            # Find the first block that has a 'text' attribute (TextBlock)
            if isinstance(block, anthropic.types.TextBlock):
                return block.text
        return None

    except Exception as e:
        print(f"  ⚠ Error generating article: {e}")
        return None


def write_articles_for_videos(videos):
    """
    Generate articles for all videos with transcripts.
    """
    print("\nGenerating articles with Claude AI...\n")
    print("=" * 60)

    articles = []

    for video in videos:
        print(f"Writing article: {video['title'][:50]}...")

        article = write_article(video)

        if article:
            articles.append({
                "title": video["title"],
                "channel": video["channel"],
                "url": video["url"],
                "article": article
            })
            print(f"  ✓ Article generated!\n")
        else:
            print(f"  ✗ Failed to generate article\n")

    print("=" * 60)
    print(f"Generated {len(articles)} articles")

    return articles


# Test it standalone
if __name__ == "__main__":
    # Test with a mock video
    test_video = {
        "title": "Test Video",
        "channel": "Test Channel",
        "url": "https://youtube.com/watch?v=test",
        "transcript": "Hello everyone, today we're going to talk about something really exciting. I've been working on this project for months and I can't wait to share it with you. The main idea is simple but powerful..."
    }

    print("Testing article generation...")
    article = write_article(test_video)
    if article:
        print("\nGenerated article:\n")
        print(article)
