from flask import Flask, render_template_string, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
# パスワードのエラーメッセージなどを画面に表示するために、秘密の鍵（任意の文字）が必要です
app.secret_key = 'super_secret_key_change_this_later'

# 🛠️ 管理者用の正しいパスワード（ここを好きな文字に変えられます）
ADMIN_PASSWORD = "secret123"

# データベースの初期設定
def init_db():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            status TEXT NOT NULL
        )
    ''')
    cursor.execute("SELECT COUNT(*) FROM books")
    if cursor.fetchone()[0] == 0:
        sample_books = [
            ("人間失格", "太宰治", "貸出可"),
            ("こころ", "夏目漱石", "貸出中"),
            ("銀河鉄道の夜", "宮沢賢治", "貸出可")
        ]
        cursor.executemany("INSERT INTO books (title, author, status) VALUES (?, ?, ?)", sample_books)
    conn.commit()
    conn.close()

init_db()

# 🎨 共通のデザイン（CSS）
COMMON_STYLE = """
<style>
    body { font-family: 'Helvetica Neue', Arial, sans-serif; background-color: #f7f9fa; color: #333; max-width: 800px; margin: 40px auto; padding: 20px; }
    h1 { color: #2c3e50; text-align: center; margin-bottom: 5px; }
    .subtitle { text-align: center; color: #7f8c8d; margin-bottom: 30px; font-size: 0.9em; }
    h2 { color: #2c3e50; margin-top: 20px; border-bottom: 2px solid #34495e; padding-bottom: 5px; }
    
    /* 📋 メニュー・表のデザイン */
    .menu-container { display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin: 30px 0; }
    .menu-card { background-color: white; padding: 20px; text-align: center; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); text-decoration: none; color: #2c3e50; font-weight: bold; transition: all 0.2s; }
    .menu-card:hover { transform: translateY(-3px); box-shadow: 0 6px 12px rgba(0,0,0,0.15); background-color: #ecf0f1; }
    .menu-icon { font-size: 2em; display: block; margin-bottom: 10px; }
    table { width: 100%; border-collapse: collapse; background-color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1); border-radius: 8px; overflow: hidden; margin-top: 15px; }
    th, td { padding: 15px; text-align: left; border-bottom: 1px solid #eee; }
    th { background-color: #34495e; color: white; font-weight: bold; }
    .badge { padding: 5px 10px; border-radius: 20px; font-size: 0.85em; font-weight: bold; }
    .status-ok { background-color: #e1f5fe; color: #0288d1; }
    .status-ng { background-color: #ffebee; color: #c62828; }
    
    /* 🛠️ フォーム・箱のデザイン */
    .form-container { background-color: white; padding: 20px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 20px; }
    .form-group { margin-bottom: 15px; }
    .form-group label { display: block; margin-bottom: 5px; font-weight: bold; }
    .form-group input, .form-group select { width: 100%; padding: 10px; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; }
    .btn { background-color: #2ecc71; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; font-size: 1em; font-weight: bold; }
    .btn:hover { background-color: #27ae60; }
    .info-box { background-color: white; padding: 20px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-top: 15px; }
    .back-home { display: inline-block; margin-top: 20px; color: #3498db; text-decoration: none; font-weight: bold; }
    
    /* ⚠️ エラーメッセージ用 */
    .error-msg { background-color: #ffebee; color: #c62828; padding: 15px; border-radius: 4px; margin-bottom: 20px; font-weight: bold; text-align: center;}
</style>
"""

def get_user_menu_html():
    return '<div class="menu-container"><a href="/news" class="menu-card"><span class="menu-icon">📢</span>お知らせ</a><a href="/calendar" class="menu-card"><span class="menu-icon">⏰</span>開館日時</a><a href="/search" class="menu-card"><span class="menu-icon">🔍</span>蔵書検索</a></div>'

def get_books_table_html():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, author, status FROM books")
    db_books = cursor.fetchall()
    conn.close()
    table_html = "<h2>📋 蔵書一覧・貸出状況</h2><table><tr><th>ID</th><th>タイトル</th><th>著者</th><th>貸出状況</th></tr>"
    for book in db_books:
        book_id, title, author, status = book
        status_html = f"<span class='badge status-ok'>{status}</span>" if status == "貸出可" else f"<span class='badge status-ng'>{status}</span>"
        table_html += f"<tr><td>{book_id}</td><td><strong>{title}</strong></td><td>{author}</td><td>{status_html}</td></tr>"
    table_html += "</table>"
    return table_html

# ----------------------------------------------------
# ページの設定
# ----------------------------------------------------

# ① ホーム画面（生徒用）
@app.route('/')
def home():
    welcome_html = '<div class="info-box" style="text-align: center; padding: 40px 20px;"><h2>こんにちは！学校の図書室へようこそ</h2><p style="color: #7f8c8d; margin-top: 10px;">上のメニューから情報を選んでください。</p></div>'
    return COMMON_STYLE + "<h1>🏫 学校の図書室ポータルサイト</h1>" + get_user_menu_html() + welcome_html

# ② お知らせ
@app.route('/news')
def news():
    return COMMON_STYLE + "<h1>🏫 学校の図書室ポータルサイト</h1>" + get_user_menu_html() + '<div class="info-box"><h2>📢 お知らせ</h2><p>新着図書が入りました！</p><a href="/" class="back-home">⬅️ ホームに戻る</a></div>'

# ③ 開館日時
@app.route('/calendar')
def calendar():
    return COMMON_STYLE + "<h1>🏫 学校の図書室ポータルサイト</h1>" + get_user_menu_html() + '<div class="info-box"><h2>⏰ 開館日時</h2><p>月〜金 昼休み・放課後</p><a href="/" class="back-home">⬅️ ホームに戻る</a></div>'

# ④ 蔵書検索（表示専用）
@app.route('/search')
def search():
    return COMMON_STYLE + "<h1>🏫 学校の図書室ポータルサイト</h1>" + get_user_menu_html() + get_books_table_html() + '<a href="/" class="back-home">⬅️ ホームに戻る</a>'


# 🔑 ⑤ パスワードを入れる「ログイン画面」
@app.route('/login', methods=['GET', 'POST'])
def login():
    error_html = ""
    # もしパスワードが間違っていたらエラーを表示する
    if request.method == 'POST':
        input_password = request.form.get('password')
        if input_password == ADMIN_PASSWORD:
            # パスワードが合っていれば、本物の管理画面（/admin_secret_page）へ進む
            return redirect(url_for('admin_page'))
        else:
            error_html = '<div class="error-msg">❌ パスワードが違います！管理用にはアクセスできません。</div>'

    login_form = f"""
    <div class="form-container" style="max-width: 400px; margin: 40px auto;">
        <h2>⚙️ 管理者ログイン</h2>
        {error_html}
        <form method="POST">
            <div class="form-group">
                <label>管理キー（パスワード）を入力してください</label>
                <input type="password" name="password" required>
            </div>
            <button type="submit" class="btn" style="width: 100%;">ログイン</button>
        </form>
        <a href="/" class="back-home" style="display:block; text-align:center;">⬅️ 生徒用ホームに戻る</a>
    </div>
    """
    return COMMON_STYLE + login_form


# ⛔ ⑥ 本物の管理者画面（ログインに成功した人だけが来れる場所）
@app.route('/admin_secret_page')
def admin_page():
    # 本来はもっと複雑なチェックをしますが、今回はURLを「/admin_secret_page」と長くして推測しにくくしています。
    form_html = """
    <div class="form-container">
        <h2>📚 新しい本を登録する（管理者専用）</h2>
        <form action="/add" method="POST">
            <div class="form-group"> <label>本のタイトル</label> <input type="text" name="title" required> </div>
            <div class="form-group"> <label>著者名</label> <input type="text" name="author" required> </div>
            <div class="form-group"> <label>貸出状況</label> <select name="status"><option value="貸出可">貸出可</option><option value="貸出中">貸出中</option></select> </div>
            <button type="submit" class="btn">本を追加する</button>
        </form>
    </div>
    """
    return COMMON_STYLE + "<h1>⚙️ 図書室管理システム</h1>" + form_html + get_books_table_html() + '<a href="/" class="back-home">⬅️ 生徒用トップページに戻る</a>'


# 本を追加する仕組み（裏側）
@app.route('/add', methods=['POST'])
def add_book():
    title = request.form.get('title')
    author = request.form.get('author')
    status = request.form.get('status')
    
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO books (title, author, status) VALUES (?, ?, ?)", (title, author, status))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_page')) # 追加した後は秘密の管理画面に戻る

if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True)



