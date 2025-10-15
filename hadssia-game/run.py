#!/usr/bin/env python3
"""
Hadssia Game Bot - Main Entry Point

This script starts the Hadssia Telegram bot with Mini App integration.
"""

import os
import sys
import asyncio
import logging
from pathlib import Path

# Add the bot directory to Python path
bot_dir = Path(__file__).parent / 'bot'
sys.path.insert(0, str(bot_dir))

try:
    from main import HadssiaBot
    from config import Config
except ImportError as e:
    print(f"Error importing bot modules: {e}")
    print("Make sure you're running this script from the project root directory.")
    sys.exit(1)

def setup_environment():
    """Setup environment variables and configuration"""
    
    # Check for .env file
    env_file = Path(__file__).parent / '.env'
    if env_file.exists():
        try:
            from dotenv import load_dotenv
            load_dotenv(env_file)
            print("Loaded environment variables from .env file")
        except ImportError:
            print("python-dotenv not installed, skipping .env file loading")
    
    # Validate required environment variables
    required_vars = ['BOT_TOKEN']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"  - {var}")
        print("\nPlease set these variables in your environment or .env file")
        return False
    
    return True

def print_startup_info():
    """Print startup information"""
    
    print("🎯 حدسیا - بات تلگرام")
    print("=" * 50)
    print(f"📁 Project directory: {Path(__file__).parent}")
    print(f"🤖 Bot token: {'✅ Set' if os.getenv('BOT_TOKEN') else '❌ Not set'}")
    print(f"🌐 WebApp URL: {os.getenv('WEBAPP_URL', 'Not set')}")
    print(f"🗄️ Database: {os.getenv('DATABASE_PATH', 'hadssia.db')}")
    print("=" * 50)

def main():
    """Main entry point"""
    
    try:
        # Setup environment
        if not setup_environment():
            sys.exit(1)
        
        # Print startup info
        print_startup_info()
        
        # Validate configuration
        if not Config.validate_config():
            print("❌ Configuration validation failed!")
            print("Please check your BOT_TOKEN and WEBAPP_URL settings.")
            sys.exit(1)
        
        print("✅ Configuration validated successfully")
        print("🚀 Starting Hadssia bot...")
        print()
        
        # Create and run bot
        bot = HadssiaBot()
        asyncio.run(bot.run())
        
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        logging.exception("Fatal error occurred")
        sys.exit(1)

if __name__ == "__main__":
    main()