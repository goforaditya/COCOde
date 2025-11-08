"""Gradio UI for Refabtor Local."""
import sys
from pathlib import Path

# Add parent directory to path so backend can be imported
sys.path.insert(0, str(Path(__file__).parent.parent))

import gradio as gr
import requests
import threading
import time
import uvicorn
from backend.main import app as fastapi_app


# API configuration
API_BASE = "http://localhost:8000"
current_chat_id = None


def start_backend():
    """Start FastAPI backend in a separate thread."""
    uvicorn.run(fastapi_app, host="0.0.0.0", port=8000, log_level="error")


def create_new_chat():
    """Create a new chat session."""
    global current_chat_id
    try:
        response = requests.post(f"{API_BASE}/api/chats", json={"title": "New Chat"})
        if response.status_code == 200:
            data = response.json()
            current_chat_id = data["id"]
            return [], get_chat_history(), f"New chat created (ID: {current_chat_id})"
        return None, None, "Error creating chat"
    except Exception as e:
        return None, None, f"Error: {str(e)}"


def get_chat_history():
    """Get list of all chats."""
    try:
        response = requests.get(f"{API_BASE}/api/chats")
        if response.status_code == 200:
            chats = response.json()
            if chats:
                chat_list = "\n".join([f"[{chat['id']}] {chat['title']}" for chat in chats])
                return chat_list
            return "No chats yet"
        return "Error loading chats"
    except Exception as e:
        return f"Error: {str(e)}"


def load_chat(chat_id):
    """Load messages from a specific chat."""
    global current_chat_id
    try:
        chat_id = int(chat_id)
        current_chat_id = chat_id
        
        response = requests.get(f"{API_BASE}/api/chats/{chat_id}/messages")
        if response.status_code == 200:
            messages = response.json()
            chat_history = []
            for msg in messages:
                if msg["role"] == "user":
                    chat_history.append((msg["content"], None))
                elif msg["role"] == "assistant":
                    if chat_history and chat_history[-1][1] is None:
                        chat_history[-1] = (chat_history[-1][0], msg["content"])
                    else:
                        chat_history.append((None, msg["content"]))
            return chat_history, f"Loaded chat {chat_id}"
        return [], f"Error loading chat {chat_id}"
    except Exception as e:
        return [], f"Error: {str(e)}"


def delete_current_chat():
    """Delete the current chat."""
    global current_chat_id
    if not current_chat_id:
        return None, None, "No chat selected"
    
    try:
        response = requests.delete(f"{API_BASE}/api/chats/{current_chat_id}")
        if response.status_code == 200:
            old_id = current_chat_id
            current_chat_id = None
            return [], get_chat_history(), f"Deleted chat {old_id}"
        return None, None, "Error deleting chat"
    except Exception as e:
        return None, None, f"Error: {str(e)}"


def send_message(message, chat_history, use_context):
    """Send a message and get AI response."""
    global current_chat_id
    
    if not message.strip():
        return chat_history, ""
    
    # Create new chat if none exists
    if not current_chat_id:
        try:
            response = requests.post(f"{API_BASE}/api/chats", json={"title": message[:50]})
            if response.status_code == 200:
                data = response.json()
                current_chat_id = data["id"]
        except Exception as e:
            chat_history.append((message, f"Error creating chat: {str(e)}"))
            return chat_history, ""
    
    # Add user message to display
    chat_history.append((message, None))
    
    try:
        # Send message to backend
        response = requests.post(
            f"{API_BASE}/api/chats/{current_chat_id}/message",
            json={"content": message, "use_context": use_context}
        )
        
        if response.status_code == 200:
            data = response.json()
            assistant_message = data["assistant_message"]["content"]
            chat_history[-1] = (message, assistant_message)
        else:
            chat_history[-1] = (message, f"Error: {response.status_code}")
    
    except Exception as e:
        chat_history[-1] = (message, f"Error: {str(e)}")
    
    return chat_history, ""


def upload_files(files, chat_id_input):
    """Upload files for context."""
    global current_chat_id
    
    if not current_chat_id and not chat_id_input:
        return "Please create or select a chat first"
    
    target_chat_id = current_chat_id if current_chat_id else int(chat_id_input)
    
    if not files:
        return "No files selected"
    
    results = []
    for file in files:
        try:
            with open(file.name, 'rb') as f:
                files_dict = {'file': (Path(file.name).name, f)}
                response = requests.post(
                    f"{API_BASE}/api/upload?chat_id={target_chat_id}",
                    files=files_dict
                )
            
            if response.status_code == 200:
                data = response.json()
                results.append(f"✓ {data['file_name']}: {data['chunks_processed']} chunks")
            else:
                results.append(f"✗ {Path(file.name).name}: Error {response.status_code}")
        
        except Exception as e:
            results.append(f"✗ {Path(file.name).name}: {str(e)}")
    
    return "\n".join(results)


def format_code_request(code, language):
    """Format code using backend."""
    if not code.strip():
        return code, "No code to format"
    
    try:
        response = requests.post(
            f"{API_BASE}/api/format",
            json={"code": code, "language": language}
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["formatted"]:
                return data["code"], "✓ Code formatted successfully"
            else:
                return code, f"✗ {data['error']}"
        return code, f"Error: {response.status_code}"
    
    except Exception as e:
        return code, f"Error: {str(e)}"


def update_config(api_base, api_key, model, temperature, max_tokens):
    """Update API configuration."""
    try:
        config_data = {}
        if api_base:
            config_data["api_base"] = api_base
        if api_key:
            config_data["api_key"] = api_key
        if model:
            config_data["model"] = model
        if temperature is not None:
            config_data["temperature"] = temperature
        if max_tokens is not None:
            config_data["max_tokens"] = max_tokens
        
        response = requests.post(f"{API_BASE}/api/config", json=config_data)
        
        if response.status_code == 200:
            return "✓ Configuration updated successfully"
        return f"✗ Error: {response.status_code}"
    
    except Exception as e:
        return f"✗ Error: {str(e)}"


def get_config():
    """Get current configuration."""
    try:
        response = requests.get(f"{API_BASE}/api/config")
        if response.status_code == 200:
            data = response.json()
            return (
                data.get("api_base", ""),
                "***" if data.get("api_key_set") else "",
                data.get("model", ""),
                data.get("temperature", 0.7),
                data.get("max_tokens", 2000)
            )
        return "", "", "", 0.7, 2000
    except:
        return "", "", "", 0.7, 2000


# Create Gradio interface
def create_ui():
    """Create the Gradio UI."""
    
    # Load custom CSS
    css_path = Path("assets/css_dark.css")
    custom_css = css_path.read_text() if css_path.exists() else ""
    
    with gr.Blocks(title="Refabtor Local", css=custom_css, theme=gr.themes.Base()) as demo:
        gr.Markdown("# 🤖 Refabtor Local")
        gr.Markdown("*Self-contained AI chat with vector search and file context*")
        
        with gr.Row():
            # Left sidebar
            with gr.Column(scale=1):
                gr.Markdown("### 📚 Chat History")
                chat_list = gr.Textbox(
                    label="Chats",
                    lines=10,
                    interactive=False,
                    value=get_chat_history()
                )
                
                with gr.Row():
                    new_chat_btn = gr.Button("➕ New Chat", size="sm")
                    delete_chat_btn = gr.Button("🗑️ Delete", size="sm", variant="stop")
                
                load_chat_id = gr.Number(label="Load Chat ID", precision=0)
                load_chat_btn = gr.Button("📂 Load Chat")
                
                gr.Markdown("### 📎 File Upload")
                file_upload = gr.File(label="Upload Files", file_count="multiple")
                upload_chat_id = gr.Number(label="Chat ID (optional)", precision=0)
                upload_btn = gr.Button("⬆️ Upload")
                upload_status = gr.Textbox(label="Upload Status", lines=3)
                
                gr.Markdown("### ⚙️ Settings")
                with gr.Accordion("API Configuration", open=False):
                    api_base_input = gr.Textbox(
                        label="API Base URL",
                        value="https://api.openai.com/v1"
                    )
                    api_key_input = gr.Textbox(
                        label="API Key",
                        type="password"
                    )
                    model_input = gr.Textbox(
                        label="Model",
                        value="gpt-4"
                    )
                    temperature_input = gr.Slider(
                        label="Temperature",
                        minimum=0.0,
                        maximum=2.0,
                        value=0.7,
                        step=0.1
                    )
                    max_tokens_input = gr.Number(
                        label="Max Tokens",
                        value=2000,
                        precision=0
                    )
                    save_config_btn = gr.Button("💾 Save Config")
                    config_status = gr.Textbox(label="Status", lines=1)
            
            # Main chat area
            with gr.Column(scale=3):
                chatbot = gr.Chatbot(
                    label="Chat",
                    height=500,
                    show_copy_button=True
                )
                
                with gr.Row():
                    msg_input = gr.Textbox(
                        label="Message",
                        placeholder="Type your message here...",
                        lines=3,
                        scale=4
                    )
                    with gr.Column(scale=1):
                        use_context_check = gr.Checkbox(
                            label="Use uploaded context",
                            value=True
                        )
                        send_btn = gr.Button("📤 Send", variant="primary")
                
                status_text = gr.Textbox(label="Status", lines=1, interactive=False)
                
                with gr.Accordion("🔧 Code Formatter", open=False):
                    code_input = gr.Code(label="Code", language="python")
                    language_select = gr.Dropdown(
                        label="Language",
                        choices=["python", "javascript"],
                        value="python"
                    )
                    format_btn = gr.Button("✨ Format Code")
                    formatted_code = gr.Code(label="Formatted Code")
                    format_status = gr.Textbox(label="Status", lines=1)
        
        # Event handlers
        new_chat_btn.click(
            create_new_chat,
            outputs=[chatbot, chat_list, status_text]
        )
        
        delete_chat_btn.click(
            delete_current_chat,
            outputs=[chatbot, chat_list, status_text]
        )
        
        load_chat_btn.click(
            load_chat,
            inputs=[load_chat_id],
            outputs=[chatbot, status_text]
        )
        
        send_btn.click(
            send_message,
            inputs=[msg_input, chatbot, use_context_check],
            outputs=[chatbot, msg_input]
        ).then(
            lambda: get_chat_history(),
            outputs=[chat_list]
        )
        
        msg_input.submit(
            send_message,
            inputs=[msg_input, chatbot, use_context_check],
            outputs=[chatbot, msg_input]
        ).then(
            lambda: get_chat_history(),
            outputs=[chat_list]
        )
        
        upload_btn.click(
            upload_files,
            inputs=[file_upload, upload_chat_id],
            outputs=[upload_status]
        )
        
        format_btn.click(
            format_code_request,
            inputs=[code_input, language_select],
            outputs=[formatted_code, format_status]
        )
        
        save_config_btn.click(
            update_config,
            inputs=[api_base_input, api_key_input, model_input, temperature_input, max_tokens_input],
            outputs=[config_status]
        )
        
        # Load config on startup
        demo.load(
            get_config,
            outputs=[api_base_input, api_key_input, model_input, temperature_input, max_tokens_input]
        )
    
    return demo


if __name__ == "__main__":
    # Start backend in separate thread
    print("Starting FastAPI backend...")
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # Wait for backend to be ready
    print("Waiting for backend to start...")
    time.sleep(3)
    
    # Create and launch UI
    print("Starting Gradio UI...")
    demo = create_ui()
    demo.launch(
        server_name="0.0.0.0",
        server_port=5000,
        share=False,
        show_error=True
    )
