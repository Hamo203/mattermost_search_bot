import requests
import os
import config
from flask import Flask, request, jsonify
import time


app = Flask(__name__)

# 環境変数から設定を読み込む
token = config.TOKEN
base_url = config.BASE_URL
team_id = config.TEAM_ID
team_name = config.TEAM_NAME
channel_id = config.CHANNEL_ID
topic_name = config.TOPIC_NAME


@app.route("/search", methods=["POST"])
def search_posts():
    # form からキーワードを取得
    keyword = request.form.get("text", "")
    channel_id = request.form.get("channel_id", "")

    # 親投稿を作成して、検索ワードを投稿
    parent_res = requests.post(
        f"{base_url}/api/v4/posts",
        headers={  
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            },        
        json={
            "channel_id": channel_id,
            "message": f"検索ワード: {keyword}"
            }
        )
    
    parent_post = parent_res.json()
    parent_id = parent_post["id"]

    #time.sleep(10)# デバッグ用の遅延

    url = f"{base_url}/api/v4/teams/{team_id}/posts/search"

    # Mattermost API に検索リクエストを送信
    res = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        json={
            "terms": keyword,
            "is_or_search": False,
            "per_page": 10,
        }
    )

    print("SEARCH STATUS:", res.status_code)

    if res.status_code != 200:
        return jsonify({"text": "検索失敗"})

    data = res.json()
    posts = data.get("posts", {})
    order = data.get("order", [])

    urls = []
    for pid in order:
        post = posts[pid]
        post_id = post["id"]
        url = f"{base_url}/{team_name}/pl/{post_id}"
        urls.append(url)
    

    for u in urls:
        # 子投稿を作成して、検索結果の URL を投稿
        requests.post(
            f"{base_url}/api/v4/posts",
            headers={  
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                },        
            json={
                "channel_id": channel_id,
                "message": u,
                "root_id": parent_id
                }
            )

    # Mattermost に検索結果を投稿
    return jsonify({
        "response_type": "ephemeral",
        "text": "post created"})

if __name__ == "__main__":   
     app.run(port=5000, debug=True)
