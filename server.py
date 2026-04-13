from flask import Flask, render_template, request, redirect, url_for, flash
import datetime

app = Flask(__name__)
app.secret_key = 'some_secret_key' # Required for flashing messages

# --- In-memory Data ---

# Movie Info
tenet_info = {
    "title": "테넷 (TENET)",
    "description": "시간의 흐름을 뒤집는 ‘인버전’을 통해 현재와 미래를 오가며 세상을 파괴하려는 사토르를 막기 위해 투입된 작전의 주도자. 인버전에 대한 정보를 가진 닐과 함께 시간을 거스르는 미래 세력에 맞서 싸운다.",
    "poster_url": "https://via.placeholder.com/400x600.png?text=TENET+Poster",
    "trailer_url": "https://www.youtube.com/embed/LdOM0x0XDMo" # Embed URL
}

# Cast Info
cast_info = {
    "director": {
        "name": "크리스토퍼 놀란",
        "bio": "영국의 영화 감독, 각본가, 프로듀서. 비선형적 서사, 현실과 꿈의 경계를 넘나드는 복잡한 플롯, 그리고 시각적 스펙터클로 유명하다.",
        "image_url": "https://via.placeholder.com/300x300.png?text=Christopher+Nolan"
    },
    "actors": [
        {"name": "존 데이비드 워싱턴", "role": "주도자", "image_url": "https://via.placeholder.com/300x300.png?text=John+David+Washington"},
        {"name": "로버트 패틴슨", "role": "닐", "image_url": "https://via.placeholder.com/300x300.png?text=Robert+Pattinson"},
        {"name": "엘리자베스 데비키", "role": "캣", "image_url": "https://via.placeholder.com/300x300.png?text=Elizabeth+Debicki"},
        {"name": "케네스 브래너", "role": "사토르", "image_url": "https://via.placeholder.com/300x300.png?text=Kenneth+Branagh"}
    ]
}

# Soundtrack
soundtrack_info = {
    "cover_url": "https://via.placeholder.com/400x400.png?text=TENET+OST"
}
soundtrack_tracks = [
    "RAINY NIGHT IN TALLINN", "WINDMILLS", "MEETING NEIL", "PRIYA", "BETRAYAL",
    "FREEPORT", "747", "FROM MUMBAI TO AMALFI", "FOILS", "SATOR", "TRUCKS IN PLACE",
    "RED ROOM BLUE ROOM", "INVERSION", "RETRIEVING THE CASE", "THE ALGORITHM",
    "POSTERITY", "THE PROTAGONIST", "THE PLAN"
]

# Gallery
gallery_images = [
    {"url": "https://via.placeholder.com/600x400.png?text=Set+Photo", "caption": "촬영 현장"},
    {"url": "https://via.placeholder.com/600x400.png?text=Set+Photo", "caption": "촬영 현장"},
    {"url": "https://via.placeholder.com/600x400.png?text=Set+Photo", "caption": "촬영 현장"},
    {"url": "https://via.placeholder.com/600x400.png?text=Set+Photo", "caption": "촬영 현장"}
]

# Forum (In-memory database)
posts = []
post_id_counter = 1
comment_id_counter = 1


# --- Routes ---

@app.route('/')
def index():
    return render_template('home.html')

@app.route('/introduction')
def introduction():
    return render_template('introduction.html', info=tenet_info)

@app.route('/cast')
def cast():
    return render_template('cast.html', cast=cast_info)

@app.route('/soundtrack')
def soundtrack_page():
    return render_template('soundtrack.html', info=soundtrack_info, tracks=soundtrack_tracks)

@app.route('/gallery')
def gallery():
    return render_template('gallery.html', images=gallery_images)

@app.route('/forum')
def forum():
    return render_template('forum.html', posts=posts)

@app.route('/post/<int:post_id>')
def view_post(post_id):
    post = next((p for p in posts if p['id'] == post_id), None)
    if post:
        return render_template('post_view.html', post=post)
    return "Post not found", 404

@app.route('/add_post', methods=['POST'])
def add_post():
    global post_id_counter
    title = request.form.get('title')
    content = request.form.get('content')
    author = request.form.get('author', 'Anonymous') or 'Anonymous'
    if title and content:
        posts.append({
            'id': post_id_counter,
            'author': author,
            'title': title,
            'content': content,
            'timestamp': datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            'comments': []
        })
        post_id_counter += 1
        flash('게시글이 성공적으로 작성되었습니다.', 'success')
    else:
        flash('제목과 내용은 비워둘 수 없습니다.', 'error')
    return redirect(url_for('forum'))

@app.route('/delete_post/<int:post_id>', methods=['POST'])
def delete_post(post_id):
    global posts
    post = next((p for p in posts if p['id'] == post_id), None)
    if post:
        posts = [p for p in posts if p['id'] != post_id]
        flash('게시글이 삭제되었습니다.', 'success')
    else:
        flash('게시글을 찾을 수 없습니다.', 'error')
    return redirect(url_for('forum'))

@app.route('/post/<int:post_id>/add_comment', methods=['POST'])
def add_comment(post_id):
    global comment_id_counter
    post = next((p for p in posts if p['id'] == post_id), None)
    comment_text = request.form.get('comment')
    comment_author = request.form.get('author', 'Anonymous') or 'Anonymous'
    if post and comment_text:
        post['comments'].append({
            'id': comment_id_counter,
            'author': comment_author,
            'text': comment_text,
            'timestamp': datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        })
        comment_id_counter += 1
        flash('댓글이 추가되었습니다.', 'success')
    else:
        flash('댓글 내용을 비워둘 수 없습니다.', 'error')
    return redirect(url_for('view_post', post_id=post_id))
    
@app.route('/delete_comment/<int:post_id>/<int:comment_id>', methods=['POST'])
def delete_comment(post_id, comment_id):
    post = next((p for p in posts if p['id'] == post_id), None)
    if post:
        comment = next((c for c in post['comments'] if c['id'] == comment_id), None)
        if comment:
            post['comments'] = [c for c in post['comments'] if c['id'] != comment_id]
            flash('댓글이 삭제되었습니다.', 'success')
        else:
            flash('댓글을 찾을 수 없습니다.', 'error')
    else:
        flash('게시글을 찾을 수 없습니다.', 'error')
    return redirect(url_for('view_post', post_id=post_id))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
