#
# chatwork_utils
#
import requests
import time

def notify(CHATWORK_API_TOKEN, CHATWORK_ROOM_ID, send_chatwork, message): 
    if message:
        if send_chatwork: # 通知を送る処理（例：LINEやSlackなど） 
            send_chatwork_message(CHATWORK_API_TOKEN, CHATWORK_ROOM_ID, message)
        else: # 通知を送らず、ターミナルに出力 
            print(message)

# 429 対策（1秒あたりのリクエスト数制限）つき Chatwork 送信
def send_chatwork_message(CHATWORK_API_TOKEN, CHATWORK_ROOM_ID, message: str):
    """Chatworkへ通知を送信（レート制限対策つき）"""
    url = f"https://api.chatwork.com/v2/rooms/{CHATWORK_ROOM_ID}/messages"
    headers = {"X-ChatWorkToken": CHATWORK_API_TOKEN}
    payload = {"body": message}

    for i in range(5):  # 最大5回リトライ
        try:
            res = requests.post(url, headers=headers, data=payload)

            if res.status_code == 200:
                print("Chatwork通知送信成功")
                time.sleep(1.5)  # 1〜2秒の送信間隔
                return True

            # レート制限（429）の場合は指数バックオフ
            if res.status_code == 429:
                wait = min(2 ** i, 10)  # 最大10秒
                print(f"Rate limit。{wait}秒待機して再試行します…")
                time.sleep(wait)
                continue

            # その他のエラー
            print(f"Chatwork通知失敗: {res.status_code} {res.text}")
            return False

        except Exception as e:
            print(f"Chatwork通知エラー: {e}")
            time.sleep(2)

    print("Chatwork通知：最大リトライ回数に到達しました")
    return False
