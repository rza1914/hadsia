import logging
import json
import asyncio
from datetime import datetime
from typing import Dict, Any

from telegram import Update, WebAppInfo
from telegram.ext import (
    Application, 
    CommandHandler, 
    CallbackQueryHandler, 
    ContextTypes,
    MessageHandler,
    filters
)

from database import Database
from game_logic import GameLogic
from config import Config
from utils import (
    setup_logging, 
    get_main_menu_keyboard,
    parse_callback_data,
    format_game_message,
    format_user_stats_message,
    format_balance_message,
    format_leaderboard_message,
    validate_prediction_data,
    log_user_action,
    get_user_display_name
)

class HadssiaBot:
    def __init__(self):
        self.config = Config()
        self.db = Database(self.config.DATABASE_PATH)
        self.game_logic = GameLogic(self.db)
        
        # Setup logging
        setup_logging(self.config.LOG_LEVEL)
        self.logger = logging.getLogger(__name__)
        
        # Create application
        self.app = Application.builder().token(self.config.BOT_TOKEN).build()
        
        # Setup handlers
        self._setup_handlers()
        
        # Start game timer
        self._setup_game_timer()
    
    def _setup_handlers(self):
        """Setup all command and callback handlers"""
        
        # Command handlers
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(CommandHandler("balance", self.balance_command))
        self.app.add_handler(CommandHandler("stats", self.stats_command))
        self.app.add_handler(CommandHandler("help", self.help_command))
        
        # Callback query handler
        self.app.add_handler(CallbackQueryHandler(self.handle_callback))
        
        # Web App data handler
        self.app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, self.handle_web_app_data))
        
        # Error handler
        self.app.add_error_handler(self.error_handler)
    
    def _setup_game_timer(self):
        """Setup periodic game checking"""
        job_queue = self.app.job_queue
        if job_queue:
            # Check for games to end every minute
            job_queue.run_repeating(self.check_games_timer, interval=60, first=10)
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        try:
            user = update.effective_user
            chat_id = update.effective_chat.id
            
            log_user_action(user.id, "start_command")
            
            # Create or get user
            user_created = self.db.create_user(
                telegram_id=user.id,
                username=user.username,
                first_name=user.first_name,
                last_name=user.last_name
            )
            
            db_user = self.db.get_user(user.id)
            if not db_user:
                await update.message.reply_text("خطا در ایجاد حساب کاربری")
                return
            
            # Send welcome message
            if user_created:
                message = self.config.get_message('welcome', coins=db_user['coins'])
                self.logger.info(f"New user registered: {user.id}")
            else:
                message = f"سلام {user.first_name}! 👋\n\nدوباره برگشتی! 🎯"
            
            keyboard = get_main_menu_keyboard()
            
            await update.message.reply_text(
                message,
                reply_markup=keyboard,
                parse_mode='HTML'
            )
            
        except Exception as e:
            self.logger.error(f"Error in start command: {e}")
            await update.message.reply_text("خطا در پردازش درخواست")
    
    async def balance_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /balance command"""
        try:
            user = update.effective_user
            log_user_action(user.id, "balance_command")
            
            db_user = self.db.get_user(user.id)
            if not db_user:
                await update.message.reply_text("ابتدا با دستور /start شروع کنید")
                return
            
            message = format_balance_message(db_user)
            await update.message.reply_text(message, parse_mode='HTML')
            
        except Exception as e:
            self.logger.error(f"Error in balance command: {e}")
            await update.message.reply_text("خطا در نمایش موجودی")
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /stats command"""
        try:
            user = update.effective_user
            log_user_action(user.id, "stats_command")
            
            db_user = self.db.get_user(user.id)
            if not db_user:
                await update.message.reply_text("ابتدا با دستور /start شروع کنید")
                return
            
            message = format_user_stats_message(db_user)
            await update.message.reply_text(message, parse_mode='HTML')
            
        except Exception as e:
            self.logger.error(f"Error in stats command: {e}")
            await update.message.reply_text("خطا در نمایش آمار")
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        try:
            user = update.effective_user
            log_user_action(user.id, "help_command")
            
            message = self.config.get_message('help')
            keyboard = get_main_menu_keyboard()
            
            await update.message.reply_text(
                message,
                reply_markup=keyboard,
                parse_mode='HTML'
            )
            
        except Exception as e:
            self.logger.error(f"Error in help command: {e}")
            await update.message.reply_text("خطا در نمایش راهنما")
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries"""
        try:
            query = update.callback_query
            user = query.from_user
            callback_data = query.data
            
            log_user_action(user.id, "callback", callback_data)
            
            await query.answer()
            
            # Parse callback data
            data = parse_callback_data(callback_data)
            action = data.get('action')
            
            if action == 'balance':
                await self._handle_balance_callback(query, user)
            elif action == 'stats':
                await self._handle_stats_callback(query, user)
            elif action == 'help':
                await self._handle_help_callback(query, user)
            elif action == 'ranking':
                await self._handle_ranking_callback(query, user)
            elif action == 'charge':
                await self._handle_charge_callback(query, user)
            elif action == 'withdraw':
                await self._handle_withdraw_callback(query, user)
            elif action == 'main_menu':
                await self._handle_main_menu_callback(query, user)
            else:
                await query.edit_message_text("عملکرد نامشخص")
                
        except Exception as e:
            self.logger.error(f"Error handling callback: {e}")
            try:
                await query.edit_message_text("خطا در پردازش درخواست")
            except:
                pass
    
    async def _handle_balance_callback(self, query, user):
        """Handle balance callback"""
        db_user = self.db.get_user(user.id)
        if not db_user:
            await query.edit_message_text("ابتدا با دستور /start شروع کنید")
            return
        
        message = format_balance_message(db_user)
        keyboard = get_main_menu_keyboard()
        
        await query.edit_message_text(
            message,
            reply_markup=keyboard,
            parse_mode='HTML'
        )
    
    async def _handle_stats_callback(self, query, user):
        """Handle stats callback"""
        db_user = self.db.get_user(user.id)
        if not db_user:
            await query.edit_message_text("ابتدا با دستور /start شروع کنید")
            return
        
        message = format_user_stats_message(db_user)
        keyboard = get_main_menu_keyboard()
        
        await query.edit_message_text(
            message,
            reply_markup=keyboard,
            parse_mode='HTML'
        )
    
    async def _handle_help_callback(self, query, user):
        """Handle help callback"""
        message = self.config.get_message('help')
        keyboard = get_main_menu_keyboard()
        
        await query.edit_message_text(
            message,
            reply_markup=keyboard,
            parse_mode='HTML'
        )
    
    async def _handle_ranking_callback(self, query, user):
        """Handle ranking callback"""
        leaderboard = self.db.get_leaderboard(10)
        message = format_leaderboard_message(leaderboard)
        keyboard = get_main_menu_keyboard()
        
        await query.edit_message_text(
            message,
            reply_markup=keyboard,
            parse_mode='HTML'
        )
    
    async def _handle_charge_callback(self, query, user):
        """Handle charge callback"""
        message = self.config.get_message('coming_soon')
        keyboard = get_main_menu_keyboard()
        
        await query.edit_message_text(
            message,
            reply_markup=keyboard,
            parse_mode='HTML'
        )
    
    async def _handle_withdraw_callback(self, query, user):
        """Handle withdraw callback"""
        message = self.config.get_message('coming_soon')
        keyboard = get_main_menu_keyboard()
        
        await query.edit_message_text(
            message,
            reply_markup=keyboard,
            parse_mode='HTML'
        )
    
    async def _handle_main_menu_callback(self, query, user):
        """Handle main menu callback"""
        db_user = self.db.get_user(user.id)
        if not db_user:
            await query.edit_message_text("ابتدا با دستور /start شروع کنید")
            return
        
        message = f"منوی اصلی 🏠\n\nسلام {user.first_name}!\n💰 موجودی شما: {db_user['coins']} سکه"
        keyboard = get_main_menu_keyboard()
        
        await query.edit_message_text(
            message,
            reply_markup=keyboard,
            parse_mode='HTML'
        )
    
    async def handle_web_app_data(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle data from Mini App"""
        try:
            user = update.effective_user
            web_app_data = update.effective_message.web_app_data.data
            
            log_user_action(user.id, "web_app_data", web_app_data[:100])
            
            # Parse JSON data
            try:
                data = json.loads(web_app_data)
            except json.JSONDecodeError:
                await update.message.reply_text("داده‌های ارسالی نامعتبر")
                return
            
            action = data.get('action')
            
            if action == 'make_prediction':
                await self._handle_prediction_from_webapp(update, user, data)
            elif action == 'get_game_status':
                await self._handle_game_status_request(update, user, data)
            else:
                await update.message.reply_text("عملکرد نامشخص")
                
        except Exception as e:
            self.logger.error(f"Error handling web app data: {e}")
            await update.message.reply_text("خطا در پردازش داده‌ها")
    
    async def _handle_prediction_from_webapp(self, update: Update, user, data: Dict):
        """Handle prediction from web app"""
        try:
            # Validate data
            validation = validate_prediction_data(data)
            if not validation['valid']:
                await update.message.reply_text(f"❌ {validation['error']}")
                return
            
            # Make prediction
            result = self.game_logic.make_prediction(
                telegram_id=user.id,
                game_id=validation['game_id'],
                prediction=validation['prediction'],
                coins_bet=validation['coins_bet']
            )
            
            if result['success']:
                # Get game info
                game = self.db.get_game(validation['game_id'])
                
                prediction_text = "📈 بالا" if validation['prediction'] == 'up' else "📉 پایین"
                
                message = self.config.get_message('prediction_success',
                    game_title=game['title'] if game else 'بازی',
                    coins_bet=validation['coins_bet'],
                    prediction=prediction_text,
                    time_left=f"{result['time_left_minutes']} دقیقه"
                )
                
                await update.message.reply_text(message, parse_mode='HTML')
                
                # Log successful prediction
                self.logger.info(f"User {user.id} made prediction: {validation}")
                
            else:
                await update.message.reply_text(f"❌ {result['error']}")
                
        except Exception as e:
            self.logger.error(f"Error handling prediction: {e}")
            await update.message.reply_text("خطا در ثبت پیش‌بینی")
    
    async def _handle_game_status_request(self, update: Update, user, data: Dict):
        """Handle game status request from web app"""
        try:
            game_type = data.get('game_type', 'dollar')
            
            # Get current game
            game = self.game_logic.get_current_game(game_type)
            if not game:
                await update.message.reply_text("بازی فعالی یافت نشد")
                return
            
            # Get game status
            game_status = self.game_logic.get_game_status(game['id'])
            if not game_status['success']:
                await update.message.reply_text("خطا در دریافت وضعیت بازی")
                return
            
            # Format and send message
            message = format_game_message(game, game_status)
            await update.message.reply_text(message, parse_mode='HTML')
            
        except Exception as e:
            self.logger.error(f"Error handling game status request: {e}")
            await update.message.reply_text("خطا در دریافت وضعیت بازی")
    
    async def check_games_timer(self, context: ContextTypes.DEFAULT_TYPE):
        """Timer callback to check and end games"""
        try:
            ended_games = self.game_logic.check_and_end_games()
            
            for game_result in ended_games:
                await self._notify_game_ended(context, game_result)
                
        except Exception as e:
            self.logger.error(f"Error in game timer: {e}")
    
    async def _notify_game_ended(self, context: ContextTypes.DEFAULT_TYPE, game_result: Dict):
        """Notify users about ended game"""
        try:
            game = game_result['game']
            winners = game_result['winners']
            
            # Create notification message
            price_change_text = self.game_logic.format_price_change(
                game_result['current_price'],
                game_result['final_price'],
                game['game_type']
            )
            
            result_text = {
                'up': 'قیمت بالا رفت! 📈',
                'down': 'قیمت پایین آمد! 📉',
                'same': 'قیمت ثابت ماند ➡️'
            }.get(game_result['correct_result'], 'نتیجه نامشخص')
            
            winners_text = ""
            if winners:
                winners_text = f"\n🎉 تعداد برنده‌ها: {len(winners)} نفر"
            else:
                winners_text = "\n😔 این دور برنده‌ای نداشتیم"
            
            message = self.config.get_message('game_ended',
                game_title=game['title'],
                price_change=price_change_text,
                result=result_text,
                winners_text=winners_text
            )
            
            # Notify all participants
            predictions = self.db.get_game_predictions(game['id'])
            notified_users = set()
            
            for prediction in predictions:
                user_id = prediction['user_id']
                
                if user_id in notified_users:
                    continue
                
                notified_users.add(user_id)
                
                try:
                    # Check if user won
                    user_won = any(w['user_id'] == user_id for w in winners)
                    
                    if user_won:
                        winner = next(w for w in winners if w['user_id'] == user_id)
                        user_message = message + f"\n\n{self.config.get_message('you_won', coins_won=winner['coins_won'])}"
                    else:
                        user_message = message + f"\n\n{self.config.get_message('you_lost')}"
                    
                    await context.bot.send_message(
                        chat_id=user_id,
                        text=user_message,
                        parse_mode='HTML'
                    )
                    
                except Exception as e:
                    self.logger.error(f"Error notifying user {user_id}: {e}")
            
            self.logger.info(f"Game {game['id']} ended, notified {len(notified_users)} users")
            
        except Exception as e:
            self.logger.error(f"Error notifying game end: {e}")
    
    async def error_handler(self, update: object, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors"""
        self.logger.error(f"Exception while handling update: {context.error}")
        
        if isinstance(update, Update) and update.effective_message:
            try:
                await update.effective_message.reply_text(
                    "خطایی رخ داده است. لطفاً دوباره تلاش کنید."
                )
            except:
                pass
    
    async def run(self):
        """Run the bot"""
        try:
            # Validate configuration
            if not self.config.validate_config():
                self.logger.error("Invalid configuration. Please check BOT_TOKEN and WEBAPP_URL.")
                return
            
            self.logger.info("Starting Hadssia bot...")
            
            # Initialize the application
            await self.app.initialize()
            
            # Start the bot
            await self.app.start()
            
            # Start polling
            await self.app.updater.start_polling()
            
            self.logger.info("Bot is running...")
            
            # Keep the bot running
            await self.app.updater.idle()
            
        except Exception as e:
            self.logger.error(f"Error running bot: {e}")
        finally:
            # Cleanup
            try:
                await self.app.stop()
            except:
                pass

if __name__ == "__main__":
    bot = HadssiaBot()
    asyncio.run(bot.run())