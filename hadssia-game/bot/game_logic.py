import random
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from database import Database
from config import Config

class GameLogic:
    def __init__(self, db: Database):
        self.db = db
        self.config = Config()
        
    def get_mock_price(self, game_type: str) -> float:
        """Generate mock price with random variation"""
        if game_type not in self.config.MOCK_PRICES:
            return 0.0
            
        price_config = self.config.MOCK_PRICES[game_type]
        base_price = price_config['current']
        change_range = price_config['change_range']
        
        # Generate random change within range
        change = random.randint(change_range[0], change_range[1])
        new_price = base_price + change
        
        # Update the base price for next time
        self.config.MOCK_PRICES[game_type]['current'] = new_price
        
        return new_price
    
    def create_new_game(self, game_type: str = 'dollar') -> Optional[Dict]:
        """Create a new game instance"""
        try:
            # Check if there's already an active game
            existing_game = self.db.get_active_game(game_type)
            if existing_game:
                return existing_game
            
            # Generate current price
            current_price = self.get_mock_price(game_type)
            
            # Calculate end time
            end_time = datetime.now() + timedelta(minutes=self.config.GAME_DURATION_MINUTES)
            
            # Create game titles and descriptions
            titles = {
                'dollar': f'💵 پیش‌بینی قیمت دلار',
                'bitcoin': f'₿ پیش‌بینی قیمت بیت کوین',
                'gold': f'🥇 پیش‌بینی قیمت طلا'
            }
            
            descriptions = {
                'dollar': f'قیمت فعلی: {current_price:,} تومان',
                'bitcoin': f'قیمت فعلی: ${current_price:,}',
                'gold': f'قیمت فعلی: ${current_price:,} در اونس'
            }
            
            title = titles.get(game_type, f'پیش‌بینی {game_type}')
            description = descriptions.get(game_type, f'قیمت فعلی: {current_price}')
            
            # Create game in database
            game_id = self.db.create_game(
                game_type=game_type,
                title=title,
                description=description,
                current_value=current_price,
                end_time=end_time
            )
            
            if game_id:
                logging.info(f"Created new {game_type} game with ID: {game_id}")
                return self.db.get_game(game_id)
            
            return None
            
        except Exception as e:
            logging.error(f"Error creating new game: {e}")
            return None
    
    def get_current_game(self, game_type: str = 'dollar') -> Optional[Dict]:
        """Get current active game or create new one"""
        game = self.db.get_active_game(game_type)
        
        if not game:
            game = self.create_new_game(game_type)
        
        return game
    
    def make_prediction(self, telegram_id: int, game_id: int, prediction: str, coins_bet: int) -> Dict:
        """Make a prediction for a game"""
        try:
            # Validate user
            user = self.db.get_user(telegram_id)
            if not user:
                return {'success': False, 'error': 'کاربر یافت نشد'}
            
            # Check if user has enough coins
            if user['coins'] < coins_bet:
                return {'success': False, 'error': 'سکه کافی ندارید'}
            
            # Validate bet amount
            if coins_bet not in self.config.BET_AMOUNTS:
                return {'success': False, 'error': 'مقدار شرط نامعتبر'}
            
            # Check if game exists and is active
            game = self.db.get_game(game_id)
            if not game:
                return {'success': False, 'error': 'بازی یافت نشد'}
            
            if game['status'] != 'active':
                return {'success': False, 'error': 'بازی فعال نیست'}
            
            # Check if game hasn't ended
            end_time = datetime.fromisoformat(game['end_time'])
            if datetime.now() >= end_time:
                return {'success': False, 'error': 'زمان بازی تمام شده'}
            
            # Check if user already has a prediction for this game
            existing_prediction = self.db.get_user_prediction(telegram_id, game_id)
            if existing_prediction:
                return {'success': False, 'error': 'شما قبلاً در این بازی شرط بسته‌اید'}
            
            # Validate prediction
            if prediction not in ['up', 'down']:
                return {'success': False, 'error': 'پیش‌بینی نامعتبر'}
            
            # Create prediction
            prediction_id = self.db.create_prediction(telegram_id, game_id, prediction, coins_bet)
            if not prediction_id:
                return {'success': False, 'error': 'خطا در ثبت پیش‌بینی'}
            
            # Deduct coins from user
            new_balance = user['coins'] - coins_bet
            self.db.update_user_coins(telegram_id, new_balance)
            
            # Calculate time left
            time_left = end_time - datetime.now()
            time_left_minutes = int(time_left.total_seconds() / 60)
            
            return {
                'success': True,
                'prediction_id': prediction_id,
                'time_left_minutes': time_left_minutes,
                'new_balance': new_balance
            }
            
        except Exception as e:
            logging.error(f"Error making prediction: {e}")
            return {'success': False, 'error': 'خطای داخلی سیستم'}
    
    def end_game(self, game_id: int) -> Dict:
        """End a game and calculate results"""
        try:
            game = self.db.get_game(game_id)
            if not game:
                return {'success': False, 'error': 'بازی یافت نشد'}
            
            if game['status'] == 'ended':
                return {'success': False, 'error': 'بازی قبلاً تمام شده'}
            
            # Generate final price
            final_price = self.get_mock_price(game['game_type'])
            current_price = game['current_value']
            
            # Determine result
            price_change = final_price - current_price
            if price_change > 0:
                correct_result = 'up'
            elif price_change < 0:
                correct_result = 'down'
            else:
                correct_result = 'same'
            
            # Update game with result
            self.db.update_game_result(game_id, final_price, correct_result)
            
            # Get all predictions for this game
            predictions = self.db.get_game_predictions(game_id)
            
            winners = []
            losers = []
            
            # Process each prediction
            for prediction in predictions:
                user_prediction = prediction['prediction']
                coins_bet = prediction['coins_bet']
                user_id = prediction['user_id']
                prediction_id = prediction['id']
                
                # Determine if user won
                won = (user_prediction == correct_result)
                
                if won:
                    # Calculate winnings
                    coins_won = int(coins_bet * self.config.WIN_MULTIPLIER)
                    
                    # Update prediction result
                    self.db.update_prediction_result(prediction_id, 'won', coins_won)
                    
                    # Get current user balance and add winnings
                    user = self.db.get_user(user_id)
                    if user:
                        new_balance = user['coins'] + coins_won
                        self.db.update_user_coins(user_id, new_balance)
                        self.db.update_user_stats(user_id, True, coins_won)
                    
                    winners.append({
                        'user_id': user_id,
                        'username': prediction['username'],
                        'first_name': prediction['first_name'],
                        'coins_won': coins_won,
                        'prediction': user_prediction
                    })
                else:
                    # Update prediction result
                    self.db.update_prediction_result(prediction_id, 'lost', 0)
                    
                    # Update user stats
                    self.db.update_user_stats(user_id, False)
                    
                    losers.append({
                        'user_id': user_id,
                        'username': prediction['username'],
                        'first_name': prediction['first_name'],
                        'prediction': user_prediction
                    })
            
            return {
                'success': True,
                'game': game,
                'current_price': current_price,
                'final_price': final_price,
                'price_change': price_change,
                'correct_result': correct_result,
                'winners': winners,
                'losers': losers,
                'total_participants': len(predictions)
            }
            
        except Exception as e:
            logging.error(f"Error ending game: {e}")
            return {'success': False, 'error': 'خطا در پایان بازی'}
    
    def check_and_end_games(self) -> List[Dict]:
        """Check for games that should end and process them"""
        ended_games = []
        
        try:
            # This is a simplified version - in production, you'd want to
            # check the database for games that have passed their end time
            
            # For now, we'll just check if there are any active dollar games
            # that have passed their end time
            active_game = self.db.get_active_game('dollar')
            if active_game:
                end_time = datetime.fromisoformat(active_game['end_time'])
                if datetime.now() >= end_time:
                    result = self.end_game(active_game['id'])
                    if result['success']:
                        ended_games.append(result)
            
        except Exception as e:
            logging.error(f"Error checking games to end: {e}")
        
        return ended_games
    
    def get_game_status(self, game_id: int) -> Dict:
        """Get current status of a game"""
        try:
            game = self.db.get_game(game_id)
            if not game:
                return {'success': False, 'error': 'بازی یافت نشد'}
            
            # Calculate time left
            end_time = datetime.fromisoformat(game['end_time'])
            now = datetime.now()
            
            if now >= end_time and game['status'] == 'active':
                # Game should end
                return {'success': True, 'status': 'should_end', 'game': game}
            
            time_left = end_time - now
            time_left_seconds = int(time_left.total_seconds())
            
            # Get participants count
            predictions = self.db.get_game_predictions(game_id)
            participants = len(predictions)
            
            return {
                'success': True,
                'status': game['status'],
                'game': game,
                'time_left_seconds': max(0, time_left_seconds),
                'participants': participants
            }
            
        except Exception as e:
            logging.error(f"Error getting game status: {e}")
            return {'success': False, 'error': 'خطا در دریافت وضعیت بازی'}
    
    def get_user_game_status(self, telegram_id: int, game_id: int) -> Dict:
        """Get user's status in a specific game"""
        try:
            prediction = self.db.get_user_prediction(telegram_id, game_id)
            game_status = self.get_game_status(game_id)
            
            if not game_status['success']:
                return game_status
            
            result = {
                'success': True,
                'has_prediction': prediction is not None,
                'game_status': game_status
            }
            
            if prediction:
                result['prediction'] = prediction
            
            return result
            
        except Exception as e:
            logging.error(f"Error getting user game status: {e}")
            return {'success': False, 'error': 'خطا در دریافت وضعیت'}
    
    def format_time_left(self, seconds: int) -> str:
        """Format time left in Persian"""
        if seconds <= 0:
            return "تمام شده"
        
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60
        
        parts = []
        if hours > 0:
            parts.append(f"{hours} ساعت")
        if minutes > 0:
            parts.append(f"{minutes} دقیقه")
        if seconds > 0 and hours == 0:
            parts.append(f"{seconds} ثانیه")
        
        return " و ".join(parts)
    
    def format_price_change(self, current: float, final: float, game_type: str = 'dollar') -> str:
        """Format price change display"""
        change = final - current
        percentage = (change / current) * 100 if current != 0 else 0
        
        symbols = {
            'dollar': 'تومان',
            'bitcoin': 'دلار',
            'gold': 'دلار'
        }
        
        symbol = symbols.get(game_type, '')
        
        if change > 0:
            return f"📈 +{change:,.0f} {symbol} (+{percentage:.1f}%)"
        elif change < 0:
            return f"📉 {change:,.0f} {symbol} ({percentage:.1f}%)"
        else:
            return f"➡️ بدون تغییر (0%)"