import requests
import os
import config

token = config.TOKEN
base_url = config.BASE_URL
team_id = config.TEAM_ID
team_name = config.TEAM_NAME
channel_id = config.CHANNEL_ID
topic_name = config.TOPIC_NAME

def search_posts(terms, per_page=10):
    url = f"{base_url}/api/v4/teams/{team_id}/posts/search"

    res = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        json={
            "terms": terms,
            "is_or_search": False,
            "per_page": per_page,
        }
    )

    print("SEARCH STATUS:", res.status_code)

    if res.status_code != 200:
        print(res.text)
        return []

    data = res.json()
    posts = data.get("posts", {})
    order = data.get("order", [])

    return [posts[pid] for pid in order]

def repost(urls):
    message = " 検索結果\n\n" + "\n".join(f"• {u}" for u in urls)

    res = requests.post(
        f"{base_url}/api/v4/posts",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        json={
            "channel_id": channel_id,
            "message": message
        }
    )

    print("REPOST STATUS:", res.status_code)
    print(res.text)

def main():
    keyword = "crontest"  
    terms = f"{keyword} in:{topic_name}"

    posts = search_posts(terms)

    urls = []
    for post in posts:
        post_id = post["id"]
        url = f"{base_url}/{team_name}/pl/{post_id}"
        urls.append(url)

    if urls:
        repost(urls)
    else:
        print("該当投稿なし")

if __name__ == "__main__":
    main()