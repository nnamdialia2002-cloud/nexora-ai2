import flet as ft
import requests
import re
import threading

def clean_text(text):
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    text = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'\1', text)
    text = re.sub(r'^\s*#{1,6}\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
    text = text.replace('**', '').replace('__', '').replace('`', '')
    return text.strip()

def main(page: ft.Page):
    page.title = "NEXORA AI"
    page.bgcolor = "#0A0A14"
    page.padding = 10
    page.theme_mode = ft.ThemeMode.DARK

    chat_column = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)

    def add_message(sender, message):
        is_you = sender == "YOU"
        bubble_color = "#1E4D8C" if is_you else "#212233"
        msg_text = ft.Text(message, color="white", size=15, selectable=True)
        controls = [msg_text]
        if not is_you:
            copy_btn = ft.ElevatedButton("COPY", height=32, width=85)
            def do_copy(e):
                page.set_clipboard(msg_text.value)
                copy_btn.text = "COPIED!"
                page.update()
                def reset():
                    import time
                    time.sleep(2)
                    copy_btn.text = "COPY"
                    page.update()
                threading.Thread(target=reset, daemon=True).start()
            copy_btn.on_click = do_copy
            controls.append(copy_btn)
        bubble = ft.Container(
            content=ft.Column(controls, spacing=5),
            bgcolor=bubble_color,
            padding=12,
            border_radius=12,
        )
        chat_column.controls.append(bubble)
        page.update()
        chat_column.scroll_to(offset=-1, duration=200)
        return msg_text

    def show_response(thinking_text_control, answer):
        thinking_text_control.value = clean_text(answer)
        page.update()
        chat_column.scroll_to(offset=-1, duration=200)

    def get_response(question, thinking_control):
        try:
            response = requests.post(
                "https://nexora-ai-em7g.onrender.com/chat",
                json={"question": question},
                timeout=120
            )
            response.raise_for_status()
            data = response.json()
            answer = data.get("answer", "NEXORA could not generate a response.")
        except requests.exceptions.Timeout:
            answer = "NEXORA is taking too long to respond. Please try again."
        except Exception as error:
            answer = "Sorry, I encountered a problem.\n\n" + str(error)
        show_response(thinking_control, answer)

    def send_message(e):
        question = input_box.value.strip()
        if not question:
            return
        input_box.value = ""
        page.update()
        add_message("YOU", question)
        thinking = add_message("NEXORA", "Thinking...")
        threading.Thread(target=get_response, args=(question, thinking), daemon=True).start()

    header = ft.Text("NEXORA AI\nYour Personal AI Assistant", size=20, weight=ft.FontWeight.BOLD, color="#4DBFFF", text_align=ft.TextAlign.CENTER)

    input_box = ft.TextField(
        hint_text="Ask NEXORA anything...",
        expand=True,
        text_size=16,
        bgcolor="#1F202E",
        color="white",
        hint_style=ft.TextStyle(color="#999999"),
        on_submit=send_message,
    )
    send_button = ft.ElevatedButton("SEND", width=85, bgcolor="#1466CC", color="white", on_click=send_message)
    input_row = ft.Row([input_box, send_button], spacing=8)

    page.add(header, chat_column, input_row)
    add_message("NEXORA", "Hello! I am NEXORA AI.\n\nAsk me anything. I am ready to help you.")

ft.app(target=main)
