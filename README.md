# Mattermost Searcb Bot

Mattermost の投稿を検索するbot 

WebSocket を用いて Mattermost に常時接続し、  
状態管理には Redis を使用します。  
常駐実行環境として Railway を利用しています。
---

## 機能概要
- ユーザの入力した検索条件に対して検索をかける
- Mattermost WebSocket API を使用してイベントを監視
- Redis によりカウント・再投稿済みフラグを管理
- Railway 上で常時稼働
---

## 使用技術
- Python
- Mattermost WebSocket API
- Redis
- Railway
- GitHub
---
## 動作要件
- Mattermost Bot 作成・権限付与済みであること
- Railway アカウント
- GitHub アカウント

---
## Railway にデプロイ
- Railway にログイン
- New Project → Deploy from GitHub Repo
- 対象のリポジトリを選択
---
## Redis Plugin を追加
- Project 画面で Add
- Database / Plugin → Redis
- Redis Service が Project 内に追加される
- Python Service 側の Variables にREDIS_URLを追加
