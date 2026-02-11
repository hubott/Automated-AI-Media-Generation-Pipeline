import os
import textwrap
import requests

SUBREDDITS = [
    "AmItheAsshole",
    "TrueOffMyChest",
    "RelationshipAdvice",
    "Confessions"
]

# ---------------- Reddit Scraper ----------------
def fetch_posts():
    posts = []
    headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/115.0 Safari/537.36"
        }
    for sub in SUBREDDITS:
        url = f"https://www.reddit.com/r/{sub}/top.json?t=day&limit=20"
        res = requests.get(url, headers=headers)
        if res.status_code != 200:
            continue
        try:
            data = res.json()
        except:
            continue
        for post in data["data"]["children"]:
            p = post["data"]
            if p["ups"] > 1500 and len(p["selftext"]) > 500:
                posts.append({
                    "title": p["title"],
                    "text": p["selftext"],
                    "ups": p["ups"],
                    "sub": sub
                })
    return posts

def choose_post(posts):
    for i, p in enumerate(posts):
        print(f"{i}: [{p['sub']}] {p['ups']} upvotes")
        print(p["title"])
        print("-" * 60)
        print(len(p["text"]))
    idx = int(input("\nPick a post number: "))
    return posts[idx]

def clean_text(text):
    text = text.replace("\n", " ")
    text = text.replace("EDIT:", "")
    text = text.replace("TL;DR", "")
    return text.strip()

posts = fetch_posts()
if not posts:
    print("No posts found. Exiting.")
    exit()

post = choose_post(posts)
script = f"{post['title']}. {clean_text(post['text'])}"
print(script)
with open("output/script.txt", "w") as f:
    f.write(script)
