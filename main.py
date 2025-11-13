from nicegui import ui, app
import random
import html

# ----------------- Data -----------------
USERS = {'admin': '1234'}
current_user = {'name': None}
BOOKS = {}  # {username: {"pages": {1: html_content}, "current": 1, "language": "English"}}

WELCOME_MESSAGES = [
    "🌸 Welcome, writer! Ready for a new chapter?",
    "✨ Salam! Let's create something beautiful today.",
    "🌍 Welcome back! The world awaits your story.",
    "📖 Time to bring your imagination to life!",
    "🕊️ A fresh page, a new beginning!"
]

# ----------------- Auth -----------------
def login(username, password):
    if USERS.get(username) == password:
        current_user['name'] = username
        if username not in BOOKS:
            BOOKS[username] = {"pages": {1: ""}, "current": 1, "language": "English"}
        ui.notify(f"Welcome {username}!", color='green')
        ui.run_javascript("window.location.href='/welcome'")
    else:
        ui.notify("Invalid username or password", color='red')

def signup(username, password):
    if not username or not password:
        ui.notify("Please enter both fields", color='orange')
        return
    if username in USERS:
        ui.notify("Username already exists", color='red')
        return
    USERS[username] = password
    ui.notify("Signup successful! You can now login.", color='green')

def logout():
    current_user['name'] = None
    ui.run_javascript("window.location.href='/'")

# ----------------- Pages -----------------
@ui.page('/')
def login_page():
    with ui.column().classes('items-center justify-center h-screen bg-gradient-to-r from-blue-100 via-purple-100 to-pink-100'):
        with ui.card().classes('p-8 w-[400px] text-center shadow-xl bg-white/90 rounded-2xl'):
            ui.label("🔐 Login / Signup").classes('text-3xl font-bold mb-6')
            username = ui.input("Username").classes('mb-2')
            password = ui.input("Password", password=True).classes('mb-4')
            with ui.row().classes('justify-center gap-3'):
                ui.button("Login", on_click=lambda: login(username.value, password.value)).classes(
                    'bg-blue-600 text-white px-5 rounded-lg hover:bg-blue-700')
                ui.button("Signup", on_click=lambda: signup(username.value, password.value)).classes(
                    'bg-purple-600 text-white px-5 rounded-lg hover:bg-purple-700')

@ui.page('/welcome')
def welcome_page():
    username = current_user.get('name', 'Guest')
    with ui.column().classes('items-center justify-center h-screen bg-gradient-to-r from-indigo-100 via-pink-100 to-blue-100'):
        with ui.card().classes('w-[600px] p-10 text-center shadow-xl bg-white/80 rounded-2xl'):
            ui.label(random.choice(WELCOME_MESSAGES)).classes('text-3xl font-bold mb-4 text-indigo-700')
            ui.label(f"Hello, {username}!").classes('text-xl text-gray-700 mb-6')
            with ui.row().classes('justify-center'):
                ui.button("About", on_click=open_about).classes(
                    'bg-purple-600 text-white px-6 py-2 rounded-xl hover:bg-purple-700 m-2')
                ui.button("Next ➡️", on_click=lambda: ui.run_javascript("window.location.href='/dashboard'")).classes(
                    'bg-blue-600 text-white px-6 py-2 rounded-xl hover:bg-blue-700 m-2')
                ui.button("Logout", on_click=logout).classes(
                    'bg-gray-300 text-black px-6 py-2 rounded-xl m-2')

def open_about():
    with ui.dialog() as d:
        with ui.card().classes('p-6 w-[480px] text-center'):
            ui.label("👨‍💻 About the Developer").classes('text-xl font-semibold mb-2')
            ui.markdown(
                "**Developer:** Abdullah Zia  \n"
                "**Project:** Multilingual Book Writing Website  \n\n"
                "**How to use:**  \n"
                "1️⃣ Log in or sign up.  \n"
                "2️⃣ Read the welcome message.  \n"
                "3️⃣ Click **Next** to open the dashboard.  \n\n"
                "Dashboard Features:  \n"
                "- Choose language  \n"
                "- Write and save pages (auto-save)  \n"
                "- Navigate pages (last, new, go to page number)  \n"
                "- Add images  \n"
                "- Voice input  \n"
                "- Formatting toolbar (bold, italic, headings, colors, bullets, numbering)  \n"
                "- View book dynamically  \n"
                "- Logout"
            )
            ui.button("Close", on_click=d.close).classes('mt-4 bg-blue-500 text-white rounded-lg')
    d.open()

# ----------------- Dashboard -----------------
@ui.page('/dashboard')
def dashboard_page():
    username = current_user.get('name', 'Guest')
    user_book = BOOKS[username]

    ui.label(f"📚 Dashboard — Hello, {username}!").classes('text-3xl font-bold mb-6')

    # Toolbar
    with ui.row().classes('gap-2 items-center mb-4 flex-wrap'):
        ui.select(
            ['English', 'Urdu', 'Hindi', 'Arabic', 'French', 'Spanish'],
            value=user_book["language"],
            on_change=lambda e: set_language(username, e.value)
        ).props('outlined').classes('w-[180px]')
        ui.button("View Book", on_click=view_book).classes('bg-indigo-600 text-white rounded-lg px-3')
        ui.button("Logout", on_click=logout).classes('bg-red-500 text-white rounded-lg px-3')
        ui.button("Start Writing", on_click=lambda: start_writing_options(username)).classes(
            'bg-green-500 text-white rounded-lg px-3')
        ui.button("Add Image", on_click=lambda: add_image(username)).classes('bg-purple-500 text-white rounded-lg px-3')
        ui.button("🎤 Voice Input", on_click=lambda: voice_input(username)).classes('bg-orange-500 text-white rounded-lg px-3')

    # Full WYSIWYG formatting toolbar
    with ui.row().classes('gap-1 mb-2 flex-wrap'):
        buttons = [
            ('B', 'bold'), ('I', 'italic'), ('U', 'underline'),
            ('H1', 'h1'), ('H2', 'h2'), ('H3', 'h3'),
            ('Left', 'justifyLeft'), ('Center', 'justifyCenter'), ('Right', 'justifyRight'),
            ('Red', 'foreColor:red'), ('Blue', 'foreColor:blue'), ('Green', 'foreColor:green'),
            ('Bullet', 'insertUnorderedList'), ('Number', 'insertOrderedList'),
            ('Indent', 'indent'), ('Outdent', 'outdent'),
        ]
        for label, cmd in buttons:
            ui.button(label, on_click=lambda e=cmd: format_text(e)).classes(
                'bg-gray-200 rounded-lg px-3 text-sm hover:bg-gray-300')

    # Font family and size
    ui.select(['Arial','Times New Roman','Courier New','Verdana'], on_change=lambda e: format_text(f'fontName:{e.value}')).classes('w-[150px]')
    ui.select([str(i) for i in range(8,48)], value='18', on_change=lambda e: format_text(f'fontSize:{e.value}')).classes('w-[80px]')

    # Rich text editor
    editor_div = ui.html(f'''
        <div id="editor" contenteditable="true" style="
            width: 100%; min-height: 400px; border: 1px solid #ccc; border-radius: 12px;
            padding: 10px; font-size: 18px; overflow-y:auto;">{user_book["pages"].get(user_book["current"], "")}</div>
    ''').classes('mb-4')

    # Auto-save button
    ui.button("Save Page", on_click=lambda: save_page(username)).classes('bg-blue-500 text-white rounded-lg px-3')

# ----------------- Functions -----------------
def set_language(username, lang):
    BOOKS[username]["language"] = lang
    ui.notify(f"Language set to {lang}", color='green')

def format_text(command):
    if ':' in command:
        cmd, value = command.split(':')
        js = f"document.execCommand('{cmd}', false, '{value}');"
    else:
        js = f"document.execCommand('{command}');"
    ui.run_javascript(js)

def save_page(username):
    user_book = BOOKS[username]
    js_get = "return document.getElementById('editor').innerHTML;"
    ui.run_javascript(js_get, lambda value: update_page_content(username, value))

def update_page_content(username, content):
    user_book = BOOKS[username]
    user_book["pages"][user_book["current"]] = content
    ui.notify(f"Page {user_book['current']} saved ✅", color='green')

def start_writing_options(username):
    user_book = BOOKS[username]
    with ui.dialog() as d:
        with ui.card().classes('p-6 w-[400px] text-center'):
            ui.label("✏️ Choose page to write").classes('text-xl font-semibold mb-4')
            ui.button("Last Page", on_click=lambda: go_to_last_page(username, d)).classes('m-2 bg-gray-200 rounded-lg px-4')
            ui.button("New Page", on_click=lambda: go_to_new_page(username, d)).classes('m-2 bg-green-500 text-white rounded-lg px-4')
            page_input = ui.input("Enter page number").classes('mb-2')
            ui.button("Go to Page", on_click=lambda: go_to_page_number(username, page_input.value, d)).classes('m-2 bg-blue-500 text-white rounded-lg px-4')
    d.open()

def go_to_last_page(username, dialog):
    user_book = BOOKS[username]
    last_page = max(user_book["pages"].keys())
    user_book["current"] = last_page
    dialog.close()
    ui.run_javascript("window.location.href='/dashboard'")

def go_to_new_page(username, dialog):
    user_book = BOOKS[username]
    new_page = max(user_book["pages"].keys()) + 1
    user_book["pages"][new_page] = ""
    user_book["current"] = new_page
    dialog.close()
    ui.run_javascript("window.location.href='/dashboard'")

def go_to_page_number(username, page_number, dialog):
    try:
        page_number = int(page_number)
    except:
        ui.notify("Invalid page number", color='red')
        return
    user_book = BOOKS[username]
    if page_number not in user_book["pages"]:
        user_book["pages"][page_number] = ""
    user_book["current"] = page_number
    dialog.close()
    ui.run_javascript("window.location.href='/dashboard'")

def view_book():
    username = current_user.get('name', 'Guest')
    user_book = BOOKS[username]
    content = ""
    for num in sorted(user_book["pages"]):
        content += f"<h3>Page {num}</h3>{user_book['pages'][num]}<hr>"
    with ui.dialog() as d:
        with ui.card().classes('p-6 w-[600px] h-[600px] overflow-auto'):
            ui.html(content)
            ui.button("Close", on_click=d.close).classes('mt-4 bg-blue-500 text-white rounded-lg')
    d.open()

def add_image(username):
    user_book = BOOKS[username]
    with ui.dialog() as d:
        with ui.card().classes('p-6 w-[400px] text-center'):
            ui.label("📷 Upload Image").classes('text-xl font-semibold mb-2')
            ui.upload(on_upload=lambda e: insert_image(username, e.url)).props('accept="image/*"')
            ui.button("Close", on_click=d.close).classes('mt-4 bg-blue-500 text-white rounded-lg')
    d.open()

def insert_image(username, img_url):
    user_book = BOOKS[username]
    current_page = user_book["current"]
    html_img = f'<img src="{img_url}" alt="image" style="max-width:100%;margin:10px 0;">'
    user_book["pages"][current_page] += html_img
    ui.notify("Image added to page ✅")
    ui.run_javascript("window.location.href='/dashboard'")

def voice_input(username):
    ui.notify("🎤 Click Start to dictate text (works in modern browsers).")
    with ui.dialog() as d:
        with ui.card().classes('p-6 w-[400px] text-center'):
            ui.label("Voice Input").classes('text-xl font-semibold mb-2')
            ui.button("Start Dictation", on_click=lambda: start_speech(username)).classes('bg-orange-500 text-white rounded-lg px-4')
            ui.button("Close", on_click=d.close).classes('mt-4 bg-blue-500 text-white rounded-lg')
    d.open()

def start_speech(username):
    js = """
    var recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    recognition.lang = 'en-US';
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    recognition.start();
    recognition.onresult = function(event) {
        var text = event.results[0][0].transcript;
        fetch('/append_text?text=' + encodeURIComponent(text));
        alert("Added: " + text);
    }
    """
    ui.run_javascript(js)

@app.get('/append_text')
async def append_text(request):
    username = current_user.get('name')
    if not username:
        return ''
    text = request.query_params.get('text', '')
    user_book = BOOKS[username]
    page = user_book["current"]
    user_book["pages"][page] += html.escape(text) + " "
    return ''

# ----------------- Run -----------------
if __name__ in {"__main__", "__mp_main__"}:
    ui.run(title="BookWriter Pro", port=8080)
