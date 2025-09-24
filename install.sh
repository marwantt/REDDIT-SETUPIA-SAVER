#!/bin/bash

echo "🚀 Setting up Reddit Media Downloader Bot..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip3 first."
    exit 1
fi

echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt

echo "📁 Creating downloads directory..."
mkdir -p downloads

echo "✅ Setup complete!"
echo ""
echo "🤖 To start the Telegram bot, run:"
echo "    python3 main.py --mode bot"
echo ""
echo "🖥️  To use command line mode, run:"
echo "    python3 main.py --mode cli --url 'REDDIT_URL_HERE'"
echo ""
echo "📖 For more information, check README.md"
