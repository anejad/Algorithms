import gradio as gr
import os
from typing import List, Tuple, Optional
import asyncio
from datetime import datetime

# LangChain imports
from langchain_openai import ChatOpenAI
from langchain.memory import ConversationBufferWindowMemory
from langchain.schema import HumanMessage, AIMessage
from langchain.callbacks.base import BaseCallbackHandler
from langchain.schema import LLMResult

# Custom callback handler for streaming
class StreamingCallbackHandler(BaseCallbackHandler):
    def __init__(self):
        self.tokens = []
        
    def on_llm_new_token(self, token: str, **kwargs) -> None:
        self.tokens.append(token)

class ChatbotBackend:
    def __init__(self):
        self.llm = None
        self.memory = ConversationBufferWindowMemory(
            k=10,  # Remember last 10 exchanges
            return_messages=True
        )
        self.streaming_handler = StreamingCallbackHandler()
        
    def initialize_llm(self, api_key: str, model: str = "gpt-3.5-turbo", temperature: float = 0.7):
        """Initialize the OpenAI LLM with provided API key"""
        try:
            self.llm = ChatOpenAI(
                openai_api_key=api_key,
                model=model,
                temperature=temperature,
                streaming=True,
                callbacks=[self.streaming_handler]
            )
            return True, "✅ Successfully connected to OpenAI!"
        except Exception as e:
            return False, f"❌ Error connecting to OpenAI: {str(e)}"
    
    def get_response(self, message: str, history: List[List[str]]) -> str:
        """Get response from the LLM"""
        if not self.llm:
            return "⚠️ Please configure your OpenAI API key first."
        
        try:
            # Add user message to memory
            self.memory.chat_memory.add_user_message(message)
            
            # Get response from LLM
            response = self.llm.invoke([HumanMessage(content=message)])
            
            # Add AI response to memory
            self.memory.chat_memory.add_ai_message(response.content)
            
            return response.content
            
        except Exception as e:
            error_msg = f"❌ Error generating response: {str(e)}"
            return error_msg

# Initialize the chatbot backend
chatbot = ChatbotBackend()

# Custom CSS for professional styling
custom_css = """
.gradio-container {
    max-width: 1200px !important;
    margin: auto !important;
}

.chat-container {
    height: 600px !important;
}

.message {
    border-radius: 15px !important;
    padding: 15px !important;
    margin: 10px 0 !important;
}

.user-message {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    color: white !important;
}

.bot-message {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%) !important;
    color: white !important;
}

.header {
    text-align: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin-bottom: 20px;
}

.settings-panel {
    background: #f8f9fa;
    padding: 20px;
    border-radius: 10px;
    border: 1px solid #e9ecef;
}
"""

def setup_openai(api_key: str, model: str, temperature: float) -> Tuple[str, str]:
    """Setup OpenAI connection"""
    if not api_key.strip():
        return "⚠️ Please enter your OpenAI API key.", "error"
    
    success, message = chatbot.initialize_llm(api_key, model, temperature)
    status = "success" if success else "error"
    return message, status

def chat_response(message: str, history: List[List[str]]) -> str:
    """Generate chat response"""
    if not message.strip():
        return "Please enter a message."
    
    response = chatbot.get_response(message, history)
    return response

def clear_chat():
    """Clear chat history and memory"""
    chatbot.memory.clear()
    return [], ""

# Create the Gradio interface
def create_interface():
    with gr.Blocks(css=custom_css, theme=gr.themes.Soft(), title="Professional AI Chatbot") as demo:
        
        # Header
        gr.HTML("""
        <div class="header">
            <h1>🤖 Professional AI Chatbot</h1>
            <p>Powered by LangChain & OpenAI | Built with Gradio</p>
        </div>
        """)
        
        with gr.Row():
            # Main chat area
            with gr.Column(scale=3):
                chatbot_interface = gr.ChatInterface(
                    fn=chat_response,
                    title="",
                    description="",
                    examples=[
                        "Hello! How can you help me today?",
                        "Explain quantum computing in simple terms",
                        "Write a Python function to sort a list",
                        "What are the benefits of renewable energy?"
                    ],
                    cache_examples=False,
                    retry_btn=None,
                    undo_btn=None,
                    clear_btn="🗑️ Clear Chat"
                )
            
            # Settings panel
            with gr.Column(scale=1):
                gr.HTML('<div class="settings-panel">')
                gr.Markdown("### ⚙️ Configuration")
                
                with gr.Group():
                    api_key_input = gr.Textbox(
                        label="🔑 OpenAI API Key",
                        type="password",
                        placeholder="sk-...",
                        info="Enter your OpenAI API key"
                    )
                    
                    model_select = gr.Dropdown(
                        label="🧠 Model",
                        choices=["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo-preview"],
                        value="gpt-3.5-turbo",
                        info="Select the OpenAI model"
                    )
                    
                    temperature_slider = gr.Slider(
                        label="🌡️ Temperature",
                        minimum=0.0,
                        maximum=2.0,
                        value=0.7,
                        step=0.1,
                        info="Controls randomness (0=focused, 2=creative)"
                    )
                    
                    setup_btn = gr.Button("🚀 Connect to OpenAI", variant="primary")
                    status_display = gr.Textbox(
                        label="Status",
                        interactive=False,
                        show_label=False
                    )
                
                gr.Markdown("### 📊 Chat Statistics")
                with gr.Group():
                    gr.Textbox(
                        label="Messages in Memory",
                        value="0",
                        interactive=False
                    )
                    gr.Textbox(
                        label="Current Time",
                        value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        interactive=False
                    )
                
                gr.Markdown("### ℹ️ About")
                gr.Markdown("""
                This chatbot uses:
                - **LangChain** for conversation management
                - **OpenAI** for language processing
                - **Gradio** for the user interface
                
                Features:
                - Conversation memory
                - Streaming responses
                - Professional UI
                - Configurable models
                """)
                
                gr.HTML('</div>')
        
        # Event handlers
        setup_btn.click(
            fn=setup_openai,
            inputs=[api_key_input, model_select, temperature_slider],
            outputs=[status_display]
        )
        
        # Footer
        gr.HTML("""
        <div style="text-align: center; margin-top: 20px; padding: 10px; color: #666;">
            <p>Built with ❤️ using Gradio, LangChain, and OpenAI</p>
        </div>
        """)
    
    return demo

if __name__ == "__main__":
    # Create and launch the interface
    demo = create_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=True,  # Creates a public link
        show_error=True,
        quiet=False
    )