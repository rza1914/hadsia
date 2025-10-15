import logging
import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from telegram import InlineKeyboardMarkup, InlineKeyboardButton
from config import Config

def setup_logging(log_level: str = "INFO"):
    """Setup logging configuration"""
    logging.basicConfig(
        format=Config.LOG_FORMAT,
        level=getattr(logging, log_level.upper()),
        handlers=[
            logging.FileHandler('hadssia_bot.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    
    # Reduce noise from telegram library
    logging.getLogger('telegram').setLevel(logging.WARNING)
    logging.getLogger('httpx').setLevel(logging.WARNING)

def format_number(number: float, decimal_places: int = 0) -> str:
    """Format number with Persian separators"""
    if decimal_places == 0:
        return f"{number:,.0f}"
    else:
        return f"{number:,.{decimal_places}f}"

def format_persian_date(date: datetime) -> str:
    """Format date in Persian style"""
    persian_months = [
        "فروردین", "اردیبهشت", "خردad", "تیر",
        "مرداد", "شهریور", "مهر", "آبان", 
        "آذر", "دی", "بهمن", "اسفند"
    ]
    
    # Simple Gregorian formatting for now
    return date.strftime("%Y/%m/%d %H:%M")

def calculate_win_rate(won_games: int, total_games: int) -> float:
    """Calculate win rate percentage"""
    if total_games == 0:
        return 0.0
    return round((won_games / total_games) * 100, 1)

def create_inline_keyboard(buttons: List[List[Dict[str, str]]]) -> InlineKeyboardMarkup:
    """Create inline keyboard from button configuration"""
    keyboard = []
    
    for row in buttons:
        keyboard_row = []
        for button in row:
            if 'web_app' in button:
                # Web App button
                keyboard_row.append(InlineKeyboardButton(
                    text=button['text'],
                    web_app=button['web_app']
                ))
            elif 'callback_data' in button:
                # Callback button
                keyboard_row.append(InlineKeyboardButton(
                    text=button['text'],
                    callback_data=button['callback_data']
                ))
            elif 'url' in button:
                # URL button
                keyboard_row.append(InlineKeyboardButton(
                    text=button['text'],
                    url=button['url']
                ))
        
        if keyboard_row:
            keyboard.append(keyboard_row)
    
    return InlineKeyboardMarkup(keyboard)

def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Get main menu inline keyboard"""
    return create_inline_keyboard(Config.KEYBOARDS['main_menu'])

def get_game_keyboard(game_type: str = 'dollar') -> InlineKeyboardMarkup:
    """Get game-specific keyboard"""
    keyboard = [
        [
            InlineKeyboardButton("📈 بالا می‌رود", callback_data=f"predict_{game_type}_up"),
            InlineKeyboardButton("📉 پایین می‌آید", callback_data=f"predict_{game_type}_down")
        ],
        [
            InlineKeyboardButton("🔄 رفرش", callback_data=f"refresh_game_{game_type}"),
            InlineKeyboardButton("🏠 منوی اصلی", callback_data="main_menu")
        ]
    ]
    
    return InlineKeyboardMarkup(keyboard)

def get_bet_amount_keyboard(game_type: str, prediction: str) -> InlineKeyboardMarkup:
    """Get bet amount selection keyboard"""
    keyboard = []
    
    # Add bet amount buttons
    bet_row = []
    for amount in Config.BET_AMOUNTS:
        bet_row.append(InlineKeyboardButton(
            f"💰 {amount} سکه",
            callback_data=f"bet_{game_type}_{prediction}_{amount}"
        ))
    
    keyboard.append(bet_row)
    
    # Add back button
    keyboard.append([
        InlineKeyboardButton("🔙 بازگشت", callback_data=f"game_{game_type}")
    ])
    
    return InlineKeyboardMarkup(keyboard)

def parse_callback_data(callback_data: str) -> Dict[str, str]:
    """Parse callback data into components"""
    parts = callback_data.split('_')
    
    if len(parts) < 2:
        return {'action': callback_data}
    
    result = {'action': parts[0]}
    
    if callback_data.startswith('predict_'):
        # predict_dollar_up
        if len(parts) >= 3:
            result['game_type'] = parts[1]
            result['prediction'] = parts[2]
    
    elif callback_data.startswith('bet_'):
        # bet_dollar_up_10
        if len(parts) >= 4:
            result['game_type'] = parts[1]
            result['prediction'] = parts[2]
            result['amount'] = int(parts[3])
    
    elif callback_data.startswith('game_'):
        # game_dollar
        if len(parts) >= 2:
            result['game_type'] = parts[1]
    
    elif callback_data.startswith('refresh_game_'):
        # refresh_game_dollar
        if len(parts) >= 3:
            result['game_type'] = parts[2]
    
    return result

def format_game_message(game: Dict, game_status: Dict) -> str:
    """Format game information message"""
    try:
        current_price = format_number(game['current_value'])
        time_left = game_status.get('time_left_seconds', 0)
        participants = game_status.get('participants', 0)
        
        # Format time left
        if time_left > 0:
            hours = time_left // 3600
            minutes = (time_left % 3600) // 60
            seconds = time_left % 60
            
            if hours > 0:
                time_str = f"{hours}:{minutes:02d}:{seconds:02d}"
            else:
                time_str = f"{minutes:02d}:{seconds:02d}"
        else:
            time_str = "تمام شده"
        
        game_type_names = {
            'dollar': 'دلار آمریکا 💵',
            'bitcoin': 'بیت کوین ₿',
            'gold': 'طلا 🥇'
        }
        
        game_name = game_type_names.get(game['game_type'], game['game_type'])
        
        message = f"""🎯 {game_name}

📊 قیمت فعلی: {current_price} تومان
⏰ زمان باقی‌مانده: {time_str}
👥 شرکت‌کنندگان: {participants} نفر

💡 پیش‌بینی کنید قیمت بالا می‌رود یا پایین؟

🎰 مقادیر شرط: {', '.join([f'{amt} سکه' for amt in Config.BET_AMOUNTS])}
💎 ضریب برد: {Config.WIN_MULTIPLIER}x"""

        return message
        
    except Exception as e:
        logging.error(f"Error formatting game message: {e}")
        return "خطا در نمایش اطلاعات بازی"

def format_user_stats_message(user: Dict) -> str:
    """Format user statistics message"""
    try:
        username = user.get('username', 'کاربر')
        coins = format_number(user['coins'])
        total_games = user['total_games']
        won_games = user['won_games']
        lost_games = total_games - won_games
        total_winnings = format_number(user['total_winnings'])
        win_rate = calculate_win_rate(won_games, total_games)
        
        # Format join date
        created_at = datetime.fromisoformat(user['created_at'])
        join_date = format_persian_date(created_at)
        
        return Config.get_message('stats',
            username=username or 'ناشناس',
            coins=coins,
            total_games=total_games,
            won_games=won_games,
            lost_games=lost_games,
            total_winnings=total_winnings,
            win_rate=win_rate,
            join_date=join_date
        )
        
    except Exception as e:
        logging.error(f"Error formatting user stats: {e}")
        return "خطا در نمایش آمار کاربر"

def format_balance_message(user: Dict) -> str:
    """Format user balance message"""
    try:
        coins = format_number(user['coins'])
        total_games = user['total_games']
        won_games = user['won_games']
        total_winnings = format_number(user['total_winnings'])
        win_rate = calculate_win_rate(won_games, total_games)
        
        return Config.get_message('balance',
            coins=coins,
            total_games=total_games,
            won_games=won_games,
            total_winnings=total_winnings,
            win_rate=win_rate
        )
        
    except Exception as e:
        logging.error(f"Error formatting balance message: {e}")
        return "خطا در نمایش موجودی"

def format_leaderboard_message(leaderboard: List[Dict]) -> str:
    """Format leaderboard message"""
    try:
        if not leaderboard:
            return "🏆 رنکینگ\n\nهنوز کسی بازی نکرده!"
        
        message = "🏆 رنکینگ برترین بازیکنان:\n\n"
        
        medals = ["🥇", "🥈", "🥉"]
        
        for i, user in enumerate(leaderboard[:10]):
            rank = i + 1
            medal = medals[i] if i < 3 else f"{rank}."
            
            name = user['first_name'] or user['username'] or 'کاربر ناشناس'
            winnings = format_number(user['total_winnings'])
            win_rate = user['win_rate']
            
            message += f"{medal} {name}\n"
            message += f"   💎 {winnings} سکه | 📈 {win_rate}%\n\n"
        
        return message
        
    except Exception as e:
        logging.error(f"Error formatting leaderboard: {e}")
        return "خطا در نمایش رنکینگ"

def validate_prediction_data(data: Dict) -> Dict[str, Any]:
    """Validate prediction data from web app"""
    try:
        required_fields = ['game_id', 'prediction', 'coins_bet']
        
        for field in required_fields:
            if field not in data:
                return {'valid': False, 'error': f'فیلد {field} یافت نشد'}
        
        # Validate prediction
        if data['prediction'] not in ['up', 'down']:
            return {'valid': False, 'error': 'پیش‌بینی نامعتبر'}
        
        # Validate bet amount
        coins_bet = int(data['coins_bet'])
        if coins_bet not in Config.BET_AMOUNTS:
            return {'valid': False, 'error': 'مقدار شرط نامعتبر'}
        
        # Validate game_id
        game_id = int(data['game_id'])
        if game_id <= 0:
            return {'valid': False, 'error': 'شناسه بازی نامعتبر'}
        
        return {
            'valid': True,
            'game_id': game_id,
            'prediction': data['prediction'],
            'coins_bet': coins_bet
        }
        
    except (ValueError, KeyError) as e:
        logging.error(f"Validation error: {e}")
        return {'valid': False, 'error': 'داده‌های ارسالی نامعتبر'}

def escape_markdown(text: str) -> str:
    """Escape special characters for Telegram MarkdownV2"""
    special_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    
    for char in special_chars:
        text = text.replace(char, f'\\{char}')
    
    return text

def safe_int(value: Any, default: int = 0) -> int:
    """Safely convert value to integer"""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default

def safe_float(value: Any, default: float = 0.0) -> float:
    """Safely convert value to float"""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def get_user_display_name(user_data: Dict) -> str:
    """Get display name for user"""
    first_name = user_data.get('first_name', '')
    last_name = user_data.get('last_name', '')
    username = user_data.get('username', '')
    
    if first_name:
        return f"{first_name} {last_name}".strip()
    elif username:
        return f"@{username}"
    else:
        return "کاربر ناشناس"

def log_user_action(telegram_id: int, action: str, details: str = ""):
    """Log user action for debugging"""
    logging.info(f"User {telegram_id} - {action}: {details}")

def chunk_list(lst: List, chunk_size: int) -> List[List]:
    """Split list into chunks of specified size"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]