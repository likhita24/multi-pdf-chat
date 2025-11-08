# htmlTemplates.py

css = """
<style>
* {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

.user-msg, .bot-msg {
    padding: 12px 16px;
    border-radius: 18px;
    margin: 10px 0;
    max-width: 55%;
    word-wrap: break-word;
}
.user-msg {
    background: #DCF8C6;
    align-self: flex-end;
    margin-left: auto; 
}
.bot-msg {
    background: #f1f0f0;
    align-self: flex-start;
    margin-right: auto;
}

.doc-name {
    display: inline-block;
    padding-top: 6px;
}

.main-title {
    font-size: 30px;
    font-weight: 650;
    margin-top: 32px;
    margin-bottom: 14px;
}

section[data-testid="stSidebar"] [data-testid="column"] {
    padding-right: 2px !important;
    padding-left: 2px !important;
}

.stButton > button[kind="primary"] {
    background-color: #4D7CFE !important;
    color: white !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
}
.stButton > button[kind="primary"]:hover {
    background-color: #3B63D3 !important;
}

[data-testid="stFileUploader"] ul,
[data-testid="stFileUploader"] div[data-testid="stFileUploaderFileList"],
[data-testid="stFileUploader"] button[kind="icon"] {
    display: none !important;
}

</style>
"""

def render_message(msg, is_user=False):
    css_class = "user-msg" if is_user else "bot-msg"
    role_label = "User" if is_user else "AI"
    return f"<div class='{css_class}'><small style='opacity:0.6'>{role_label}</small><br>{msg}</div>"

