import requests
import config
from flask import Flask, request, jsonify
import threading
import time 

app = Flask(__name__)

token = config.TOKEN
base_url = config.BASE_URL
team_id = config.TEAM_ID
team_name = config.TEAM_NAME


@app.route("/search", methods=["POST"])
def search_posts():
    keyword = request.form.get("text", "")
    channel_id = request.form.get("channel_id", "")

    print(f"[START] keyword={keyword}")

    # ✅ threadで裏処理スタート
    threading.Thread(
        target=do_search,
        args=(keyword, channel_id)
    ).start()

    # ✅ 即レス（UIブロック防止）
    return jsonify({
        "response_type": "ephemeral",
        "text": f"検索開始: {keyword}"
    })


def do_search(keyword, channel_id):
    try:
        print(f"[THREAD START] keyword={keyword}")

        # ✅ ① 親投稿（すぐ出る）
        parent_res = requests.post(
            f"{base_url}/api/v4/posts",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            json={
                "channel_id": channel_id,
                "message": f" 検索ワード: {keyword}"
            }
        )

        parent_data = parent_res.json()
        parent_id = parent_data.get("id")

        if not parent_id:
            print("[ERROR] 親投稿失敗")
            return

        print("[PARENT CREATED]", parent_id)

        # ✅ ② 検索API（ここが重い処理）
        #time.sleep(10)# デバッグ用の遅延

        res = requests.post(
            f"{base_url}/api/v4/teams/{team_id}/posts/search",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            json={
                "terms": keyword,
                "is_or_search": False,
                "per_page": 5,
            }
        )

        print("SEARCH STATUS:", res.status_code)

        if res.status_code != 200:
            requests.post(
                f"{base_url}/api/v4/posts",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                json={
                    "channel_id": channel_id,
                    "root_id": parent_id,
                    "message": "検索失敗"
                }
            )
            return

        data = res.json()
        posts = data.get("posts", {})
        order = data.get("order", [])

        # ✅ ③ URL作成
        urls = []
        for pid in order:
            post_id = posts[pid]["id"]
            link = f"{base_url}/{team_name}/pl/{post_id}"
            urls.append(link)

        # ✅ ④ 結果投稿（スレッド）
        if not urls:
            requests.post(
                f"{base_url}/api/v4/posts",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                json={
                    "channel_id": channel_id,
                    "root_id": parent_id,
                    "message": "該当投稿なし"
                }
            )
        else:
            for u in urls:
                requests.post(
                    f"{base_url}/api/v4/posts",
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "channel_id": channel_id,
                        "root_id": parent_id,
                        "message": u
                    }
                )

        print(f"[DONE] keyword={keyword}")

    except Exception as e:
        print("[ERROR]", e)


if __name__ == "__main__":
    app.run(port=5000, debug=True)
