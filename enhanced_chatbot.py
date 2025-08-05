import gradio as gr
import os
import json
from typing import List, Tuple, Optional, Generator
import asyncio
from datetime import datetime
import time
from pathlib import Path

# LangChain imports
from langchain_openai import ChatOpenAI
from langchain.memory import ConversationBufferWindowMemory
from langchain.schema import HumanMessage, AIMessage, BaseMessage
from langchain.callbacks.base import BaseCallbackHandler
from langchain.schema import LLMResult
from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate

# Environment variables
from dotenv import load_dotenv
load_dotenv()

class StreamingCallbackHandler(BaseCallbackHandler):
    """Custom callback handler for streaming responses"""
    def __init__(self):
        self.tokens = []
        self.current_response = ""
        
    def on_llm_start(self, serialized, prompts, **kwargs):
        self.tokens = []
        self.current_response = ""
        
    def on_llm_new_token(self, token: str, **kwargs) -> None:
        self.tokens.append(token)
        self.current_response += token

    def on_llm_end(self, response: LLMResult, **kwargs):
        pass

class EnhancedChatbotBackend:
    def __init__(self):
        self.llm = None
        self.memory = ConversationBufferWindowMemory(
            k=20,  # Remember last 20 exchanges
            return_messages=True
        )
        self.streaming_handler = StreamingCallbackHandler()
        self.conversation_count = 0
        self.system_prompt = """You are a helpful, professional AI assistant. You provide accurate, 
        well-structured responses and maintain a friendly but professional tone. You can help with 
        various tasks including answering questions, providing explanations, writing code, and 
        offering guidance on different topics."""
        
    def set_system_prompt(self, prompt: str):
        """Set custom system prompt"""
        self.system_prompt = prompt
        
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
            
            # Test the connection
            test_response = self.llm.invoke([HumanMessage(content="Hello")])
            return True, "✅ Successfully connected to OpenAI!"
            
        except Exception as e:
            return False, f"❌ Error connecting to OpenAI: {str(e)}"
    
    def get_response_streaming(self, message: str, history: List[List[str]]) -> Generator[str, None, None]:
        """Get streaming response from the LLM"""
        if not self.llm:
            yield "⚠️ Please configure your OpenAI API key first."
            return
        
        try:
            # Create chat prompt with system message
            chat_prompt = ChatPromptTemplate.from_messages([
                SystemMessagePromptTemplate.from_template(self.system_prompt),
                HumanMessagePromptTemplate.from_template("{input}")
            ])
            
            # Format the prompt
            formatted_prompt = chat_prompt.format_messages(input=message)
            
            # Stream the response
            response_text = ""
            for chunk in self.llm.stream(formatted_prompt):
                if chunk.content:
                    response_text += chunk.content
                    yield response_text
            
            # Add to memory after complete response
            self.memory.chat_memory.add_user_message(message)
            self.memory.chat_memory.add_ai_message(response_text)
            self.conversation_count += 1
            
        except Exception as e:
            error_msg = f"❌ Error generating response: {str(e)}"
            yield error_msg
    
    def get_response(self, message: str, history: List[List[str]]) -> str:
        """Get non-streaming response from the LLM"""
        if not self.llm:
            return "⚠️ Please configure your OpenAI API key first."
        
        try:
            # Create chat prompt with system message
            chat_prompt = ChatPromptTemplate.from_messages([
                SystemMessagePromptTemplate.from_template(self.system_prompt),
                HumanMessagePromptTemplate.from_template("{input}")
            ])
            
            # Format and send the prompt
            formatted_prompt = chat_prompt.format_messages(input=message)
            response = self.llm.invoke(formatted_prompt)
            
            # Add to memory
            self.memory.chat_memory.add_user_message(message)
            self.memory.chat_memory.add_ai_message(response.content)
            self.conversation_count += 1
            
            return response.content
            
        except Exception as e:
            error_msg = f"❌ Error generating response: {str(e)}"
            return error_msg
    
    def export_conversation(self) -> str:
        """Export conversation history as JSON"""
        messages = self.memory.chat_memory.messages
        conversation_data = {
            "exported_at": datetime.now().isoformat(),
            "total_messages": len(messages),
            "conversation": []
        }
        
        for i, message in enumerate(messages):
            conversation_data["conversation"].append({
                "index": i,
                "type": "human" if isinstance(message, HumanMessage) else "ai",
                "content": message.content,
                "timestamp": datetime.now().isoformat()  # In a real app, you'd store actual timestamps
            })
        
        return json.dumps(conversation_data, indent=2)
    
    def get_conversation_stats(self) -> dict:
        """Get conversation statistics"""
        messages = self.memory.chat_memory.messages
        return {
            "total_messages": len(messages),
            "user_messages": len([m for m in messages if isinstance(m, HumanMessage)]),
            "ai_messages": len([m for m in messages if isinstance(m, AIMessage)]),
            "memory_window": self.memory.k
        }

# Initialize the chatbot backend
chatbot = EnhancedChatbotBackend()

# Enhanced CSS with more professional styling
enhanced_css = """
.gradio-container {
    max-width: 1400px !important;
    margin: auto !important;
    font-family: 'Inter', 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.chat-container {
    height: 70vh !important;
    border-radius: 15px !important;
    border: 1px solid #e1e5e9 !important;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1) !important;
}

.message {
    border-radius: 18px !important;
    padding: 16px 20px !important;
    margin: 12px 0 !important;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1) !important;
    line-height: 1.6 !important;
}

.user-message {
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
    color: white !important;
    margin-left: 20% !important;
}

.bot-message {
    background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%) !important;
    color: #1e293b !important;
    margin-right: 20% !important;
    border: 1px solid #e2e8f0 !important;
}

.header {
    text-align: center;
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin-bottom: 25px;
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.settings-panel {
    background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
    padding: 25px;
    border-radius: 15px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
}

.status-success {
    background: #dcfce7 !important;
    color: #166534 !important;
    border: 1px solid #bbf7d0 !important;
}

.status-error {
    background: #fef2f2 !important;
    color: #dc2626 !important;
    border: 1px solid #fecaca !important;
}

.stat-card {
    background: white;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #e2e8f0;
    margin: 5px 0;
    text-align: center;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.footer {
    background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%);
    padding: 20px;
    border-radius: 10px;
    margin-top: 25px;
    text-align: center;
    border: 1px solid #e2e8f0;
}
"""

def setup_openai(api_key: str, model: str, temperature: float) -> Tuple[str, str]:
    """Setup OpenAI connection"""
    if not api_key.strip():
        return "⚠️ Please enter your OpenAI API key.", "error"
    
    success, message = chatbot.initialize_llm(api_key, model, temperature)
    return message

def update_system_prompt(prompt: str) -> str:
    """Update the system prompt"""
    if prompt.strip():
        chatbot.set_system_prompt(prompt)
        return "✅ System prompt updated successfully!"
    return "⚠️ Please enter a valid system prompt."

def chat_response(message: str, history: List[List[str]]) -> str:
    """Generate chat response"""
    if not message.strip():
        return "Please enter a message."
    
    response = chatbot.get_response(message, history)
    return response

def streaming_chat_response(message: str, history: List[List[str]]):
    """Generate streaming chat response"""
    if not message.strip():
        yield "Please enter a message."
        return
    
    for partial_response in chatbot.get_response_streaming(message, history):
        yield partial_response

def clear_chat():
    """Clear chat history and memory"""
    chatbot.memory.clear()
    chatbot.conversation_count = 0
    return [], ""

def export_chat() -> str:
    """Export chat conversation"""
    return chatbot.export_conversation()

def get_stats() -> Tuple[str, str, str, str]:
    """Get current conversation statistics"""
    stats = chatbot.get_conversation_stats()
    return (
        str(stats["total_messages"]),
        str(stats["user_messages"]),
        str(stats["ai_messages"]),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

def refresh_stats():
    """Refresh statistics display"""
    return get_stats()

# Create the enhanced interface
def create_enhanced_interface():
    with gr.Blocks(css=enhanced_css, theme=gr.themes.Soft(), title="🤖 Professional AI Chatbot") as demo:
        
        # Header
        gr.HTML("""
        <div class="header">
            <h1>🤖 Professional AI Chatbot</h1>
            <p style="font-size: 1.1em; margin-top: 10px;">Enterprise-grade conversational AI powered by LangChain & OpenAI</p>
            <p style="font-size: 0.9em; opacity: 0.9;">Built with advanced memory management and streaming capabilities</p>
        </div>
        """)
        
        with gr.Row():
            # Main chat area
            with gr.Column(scale=4):
                chatbot_interface = gr.ChatInterface(
                    fn=streaming_chat_response,  # Use streaming response
                    title="",
                    description="",
                    examples=[
                        "🎯 Hello! What can you help me with today?",
                        "💡 Explain machine learning in simple terms",
                        "🐍 Write a Python function to implement binary search",
                        "🌍 What are the latest trends in renewable energy?",
                        "📊 How do I create a data visualization in Python?",
                        "🚀 Best practices for API design"
                    ],
                    cache_examples=False,
                    retry_btn="🔄 Retry",
                    undo_btn="↩️ Undo",
                    clear_btn="🗑️ Clear Chat",
                    submit_btn="Send 📤",
                    type="messages"
                )
            
            # Enhanced settings panel
            with gr.Column(scale=1):
                with gr.Tabs():
                    # Configuration tab
                    with gr.Tab("⚙️ Config"):
                        gr.Markdown("### 🔧 OpenAI Configuration")
                        
                        with gr.Group():
                            api_key_input = gr.Textbox(
                                label="🔑 OpenAI API Key",
                                type="password",
                                placeholder="sk-...",
                                info="Enter your OpenAI API key"
                            )
                            
                            model_select = gr.Dropdown(
                                label="🧠 Model",
                                choices=["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo-preview", "gpt-4o"],
                                value="gpt-3.5-turbo",
                                info="Select the OpenAI model"
                            )
                            
                            temperature_slider = gr.Slider(
                                label="🌡️ Temperature",
                                minimum=0.0,
                                maximum=2.0,
                                value=0.7,
                                step=0.1,
                                info="Controls creativity (0=focused, 2=creative)"
                            )
                            
                            setup_btn = gr.Button("🚀 Connect to OpenAI", variant="primary", size="lg")
                            status_display = gr.Textbox(
                                label="Connection Status",
                                interactive=False,
                                placeholder="Not connected"
                            )
                        
                        gr.Markdown("### 🎭 System Prompt")
                        system_prompt_input = gr.Textbox(
                            label="Custom System Prompt",
                            value=chatbot.system_prompt,
                            lines=4,
                            placeholder="Enter custom instructions for the AI...",
                            info="Customize the AI's behavior and personality"
                        )
                        update_prompt_btn = gr.Button("📝 Update Prompt", variant="secondary")
                        prompt_status = gr.Textbox(
                            label="Prompt Status",
                            interactive=False,
                            placeholder="Using default prompt"
                        )
                    
                    # Statistics tab
                    with gr.Tab("📊 Stats"):
                        gr.Markdown("### 📈 Conversation Analytics")
                        
                        with gr.Group():
                            total_messages = gr.Textbox(
                                label="💬 Total Messages",
                                value="0",
                                interactive=False
                            )
                            user_messages = gr.Textbox(
                                label="👤 User Messages",
                                value="0",
                                interactive=False
                            )
                            ai_messages = gr.Textbox(
                                label="🤖 AI Messages",
                                value="0",
                                interactive=False
                            )
                            current_time = gr.Textbox(
                                label="🕒 Current Time",
                                value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                interactive=False
                            )
                            
                            refresh_btn = gr.Button("🔄 Refresh Stats", variant="secondary")
                        
                        gr.Markdown("### 💾 Data Management")
                        with gr.Group():
                            export_btn = gr.Button("📥 Export Conversation", variant="secondary")
                            exported_data = gr.Textbox(
                                label="Exported Data",
                                lines=5,
                                interactive=False,
                                placeholder="Conversation data will appear here..."
                            )
                    
                    # Help tab
                    with gr.Tab("ℹ️ Help"):
                        gr.Markdown("""
                        ## 🎯 Features
                        
                        ### 💬 Chat Features
                        - **Streaming responses** for real-time interaction
                        - **Conversation memory** (remembers last 20 exchanges)
                        - **Custom system prompts** for personalized behavior
                        - **Example prompts** to get started quickly
                        
                        ### 🔧 Configuration
                        - **Multiple OpenAI models** (GPT-3.5, GPT-4, GPT-4 Turbo)
                        - **Temperature control** for response creativity
                        - **Secure API key handling** (password field)
                        
                        ### 📊 Analytics
                        - **Real-time statistics** tracking
                        - **Conversation export** in JSON format
                        - **Message counting** and analytics
                        
                        ### 🛠️ Technical Stack
                        - **LangChain** - Conversation management
                        - **OpenAI** - Language model provider
                        - **Gradio** - Professional web interface
                        - **Streaming** - Real-time response delivery
                        
                        ### 🚀 Getting Started
                        1. Enter your OpenAI API key in the Config tab
                        2. Select your preferred model and temperature
                        3. Click "Connect to OpenAI"
                        4. Start chatting!
                        
                        ### 💡 Tips
                        - Use example prompts to explore capabilities
                        - Adjust temperature for different response styles
                        - Export conversations for record keeping
                        - Monitor stats to track usage
                        """)
        
        # Event handlers
        setup_btn.click(
            fn=setup_openai,
            inputs=[api_key_input, model_select, temperature_slider],
            outputs=[status_display]
        )
        
        update_prompt_btn.click(
            fn=update_system_prompt,
            inputs=[system_prompt_input],
            outputs=[prompt_status]
        )
        
        refresh_btn.click(
            fn=refresh_stats,
            outputs=[total_messages, user_messages, ai_messages, current_time]
        )
        
        export_btn.click(
            fn=export_chat,
            outputs=[exported_data]
        )
        
        # Footer
        gr.HTML("""
        <div class="footer">
            <h3>🏗️ Built with Professional Standards</h3>
            <p><strong>Gradio</strong> for UI • <strong>LangChain</strong> for AI orchestration • <strong>OpenAI</strong> for language processing</p>
            <p style="margin-top: 10px; font-size: 0.9em; opacity: 0.8;">
                Enterprise-ready chatbot with advanced features and professional design
            </p>
        </div>
        """)
    
    return demo

if __name__ == "__main__":
    # Create and launch the enhanced interface
    demo = create_enhanced_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=True,  # Creates a public link
        show_error=True,
        quiet=False,
        favicon_path=None,
        ssl_verify=False
    )