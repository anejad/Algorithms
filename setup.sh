#!/bin/bash

# Professional AI Chatbot Setup Script
# This script sets up the environment and installs all dependencies

echo "🤖 Professional AI Chatbot Setup"
echo "=================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if running as root for system packages
check_system_packages() {
    echo -e "\n${BLUE}📦 Checking system requirements...${NC}"
    
    # Check if python3-venv is available
    if python3 -m venv --help &> /dev/null; then
        echo -e "${GREEN}✅ python3-venv is available${NC}"
        return 0
    else
        echo -e "${YELLOW}⚠️  python3-venv not available${NC}"
        echo "Installing system packages..."
        
        # Try to install with sudo
        if command -v sudo &> /dev/null; then
            sudo apt update && sudo apt install -y python3-venv python3-pip
        else
            echo -e "${RED}❌ sudo not available. Please install python3-venv manually:${NC}"
            echo "   apt install python3-venv python3-pip"
            return 1
        fi
    fi
}

# Create virtual environment
create_venv() {
    echo -e "\n${BLUE}🏗️  Creating virtual environment...${NC}"
    
    if [ -d "chatbot_env" ]; then
        echo -e "${YELLOW}⚠️  Virtual environment already exists${NC}"
        read -p "Remove existing environment? (y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm -rf chatbot_env
            echo -e "${GREEN}✅ Removed existing environment${NC}"
        else
            echo -e "${BLUE}ℹ️  Using existing environment${NC}"
            return 0
        fi
    fi
    
    python3 -m venv chatbot_env
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Virtual environment created${NC}"
        return 0
    else
        echo -e "${RED}❌ Failed to create virtual environment${NC}"
        return 1
    fi
}

# Install Python dependencies
install_dependencies() {
    echo -e "\n${BLUE}📦 Installing Python dependencies...${NC}"
    
    # Activate virtual environment
    source chatbot_env/bin/activate
    
    # Upgrade pip
    pip install --upgrade pip
    
    # Install dependencies
    pip install gradio>=4.0.0 langchain>=0.1.0 langchain-openai>=0.1.0 openai>=1.0.0 python-dotenv>=1.0.0 pydantic>=2.0.0 typing-extensions>=4.0.0
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Dependencies installed successfully${NC}"
        return 0
    else
        echo -e "${RED}❌ Failed to install dependencies${NC}"
        return 1
    fi
}

# Create activation script
create_run_script() {
    echo -e "\n${BLUE}📝 Creating run script...${NC}"
    
    cat > run_chatbot.sh << 'EOF'
#!/bin/bash

# Activate virtual environment and run chatbot
echo "🤖 Starting Professional AI Chatbot..."

if [ ! -d "chatbot_env" ]; then
    echo "❌ Virtual environment not found. Run setup.sh first."
    exit 1
fi

# Activate virtual environment
source chatbot_env/bin/activate

# Check if enhanced version exists, otherwise use basic
if [ -f "enhanced_chatbot.py" ]; then
    echo "🚀 Launching enhanced chatbot..."
    python enhanced_chatbot.py
elif [ -f "chatbot_frontend.py" ]; then
    echo "🚀 Launching basic chatbot..."
    python chatbot_frontend.py
else
    echo "❌ No chatbot files found!"
    exit 1
fi
EOF

    chmod +x run_chatbot.sh
    echo -e "${GREEN}✅ Run script created${NC}"
}

# Main setup function
main() {
    echo -e "\n${BLUE}🔍 Starting setup process...${NC}"
    
    # Check system packages
    if ! check_system_packages; then
        echo -e "${RED}❌ System package installation failed${NC}"
        exit 1
    fi
    
    # Create virtual environment
    if ! create_venv; then
        echo -e "${RED}❌ Virtual environment creation failed${NC}"
        exit 1
    fi
    
    # Install dependencies
    if ! install_dependencies; then
        echo -e "${RED}❌ Dependency installation failed${NC}"
        exit 1
    fi
    
    # Create run script
    create_run_script
    
    echo -e "\n${GREEN}🎉 Setup completed successfully!${NC}"
    echo -e "\n${BLUE}📋 Next steps:${NC}"
    echo "1. Get your OpenAI API key from https://platform.openai.com/"
    echo "2. Run the chatbot: ./run_chatbot.sh"
    echo "3. Enter your API key in the web interface"
    echo "4. Start chatting!"
    
    echo -e "\n${BLUE}📁 Files created:${NC}"
    echo "- chatbot_env/ (virtual environment)"
    echo "- run_chatbot.sh (launch script)"
    
    echo -e "\n${YELLOW}💡 Tip: You can also run manually:${NC}"
    echo "source chatbot_env/bin/activate && python enhanced_chatbot.py"
}

# Run main function
main