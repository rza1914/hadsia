import sqlite3
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Tuple
import os

class Database:
    def __init__(self, db_path: str = "hadssia.db"):
        self.db_path = db_path
        self.init_database()
        
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Create users table
                cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER UNIQUE NOT NULL,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    coins INTEGER DEFAULT 100,
                    total_games INTEGER DEFAULT 0,
                    won_games INTEGER DEFAULT 0,
                    total_winnings INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                ''')
                
                # Create games table
                cursor.execute('''
                CREATE TABLE IF NOT EXISTS games (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    game_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    current_value REAL,
                    target_value REAL,
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    end_time TIMESTAMP NOT NULL,
                    status TEXT DEFAULT 'active',
                    correct_result TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                ''')
                
                # Create predictions table
                cursor.execute('''
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    game_id INTEGER NOT NULL,
                    prediction TEXT NOT NULL,
                    coins_bet INTEGER NOT NULL,
                    coins_won INTEGER DEFAULT 0,
                    result TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (telegram_id),
                    FOREIGN KEY (game_id) REFERENCES games (id)
                )
                ''')
                
                conn.commit()
                logging.info("Database initialized successfully")
                
        except sqlite3.Error as e:
            logging.error(f"Database initialization error: {e}")
            raise
    
    def create_user(self, telegram_id: int, username: str = None, first_name: str = None, last_name: str = None) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                INSERT OR IGNORE INTO users (telegram_id, username, first_name, last_name)
                VALUES (?, ?, ?, ?)
                ''', (telegram_id, username, first_name, last_name))
                
                conn.commit()
                return cursor.rowcount > 0
                
        except sqlite3.Error as e:
            logging.error(f"Error creating user: {e}")
            return False
    
    def get_user(self, telegram_id: int) -> Optional[Dict]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM users WHERE telegram_id = ?', (telegram_id,))
                row = cursor.fetchone()
                return dict(row) if row else None
                
        except sqlite3.Error as e:
            logging.error(f"Error getting user: {e}")
            return None
    
    def update_user_coins(self, telegram_id: int, coins: int) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                UPDATE users 
                SET coins = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE telegram_id = ?
                ''', (coins, telegram_id))
                
                conn.commit()
                return cursor.rowcount > 0
                
        except sqlite3.Error as e:
            logging.error(f"Error updating user coins: {e}")
            return False
    
    def update_user_stats(self, telegram_id: int, won: bool, winnings: int = 0) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                if won:
                    cursor.execute('''
                    UPDATE users 
                    SET total_games = total_games + 1, 
                        won_games = won_games + 1,
                        total_winnings = total_winnings + ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE telegram_id = ?
                    ''', (winnings, telegram_id))
                else:
                    cursor.execute('''
                    UPDATE users 
                    SET total_games = total_games + 1,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE telegram_id = ?
                    ''', (telegram_id,))
                
                conn.commit()
                return cursor.rowcount > 0
                
        except sqlite3.Error as e:
            logging.error(f"Error updating user stats: {e}")
            return False
    
    def create_game(self, game_type: str, title: str, description: str, current_value: float, end_time: datetime) -> Optional[int]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                INSERT INTO games (game_type, title, description, current_value, end_time)
                VALUES (?, ?, ?, ?, ?)
                ''', (game_type, title, description, current_value, end_time))
                
                conn.commit()
                return cursor.lastrowid
                
        except sqlite3.Error as e:
            logging.error(f"Error creating game: {e}")
            return None
    
    def get_active_game(self, game_type: str) -> Optional[Dict]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                SELECT * FROM games 
                WHERE game_type = ? AND status = 'active' AND end_time > CURRENT_TIMESTAMP
                ORDER BY created_at DESC LIMIT 1
                ''', (game_type,))
                
                row = cursor.fetchone()
                return dict(row) if row else None
                
        except sqlite3.Error as e:
            logging.error(f"Error getting active game: {e}")
            return None
    
    def get_game(self, game_id: int) -> Optional[Dict]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM games WHERE id = ?', (game_id,))
                row = cursor.fetchone()
                return dict(row) if row else None
                
        except sqlite3.Error as e:
            logging.error(f"Error getting game: {e}")
            return None
    
    def update_game_result(self, game_id: int, target_value: float, correct_result: str) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                UPDATE games 
                SET target_value = ?, correct_result = ?, status = 'ended'
                WHERE id = ?
                ''', (target_value, correct_result, game_id))
                
                conn.commit()
                return cursor.rowcount > 0
                
        except sqlite3.Error as e:
            logging.error(f"Error updating game result: {e}")
            return False
    
    def create_prediction(self, user_id: int, game_id: int, prediction: str, coins_bet: int) -> Optional[int]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                INSERT INTO predictions (user_id, game_id, prediction, coins_bet)
                VALUES (?, ?, ?, ?)
                ''', (user_id, game_id, prediction, coins_bet))
                
                conn.commit()
                return cursor.lastrowid
                
        except sqlite3.Error as e:
            logging.error(f"Error creating prediction: {e}")
            return None
    
    def get_user_prediction(self, user_id: int, game_id: int) -> Optional[Dict]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                SELECT * FROM predictions 
                WHERE user_id = ? AND game_id = ?
                ORDER BY created_at DESC LIMIT 1
                ''', (user_id, game_id))
                
                row = cursor.fetchone()
                return dict(row) if row else None
                
        except sqlite3.Error as e:
            logging.error(f"Error getting user prediction: {e}")
            return None
    
    def get_game_predictions(self, game_id: int) -> List[Dict]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                SELECT p.*, u.username, u.first_name 
                FROM predictions p
                JOIN users u ON p.user_id = u.telegram_id
                WHERE p.game_id = ?
                ORDER BY p.created_at
                ''', (game_id,))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except sqlite3.Error as e:
            logging.error(f"Error getting game predictions: {e}")
            return []
    
    def update_prediction_result(self, prediction_id: int, result: str, coins_won: int = 0) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                UPDATE predictions 
                SET result = ?, coins_won = ?
                WHERE id = ?
                ''', (result, coins_won, prediction_id))
                
                conn.commit()
                return cursor.rowcount > 0
                
        except sqlite3.Error as e:
            logging.error(f"Error updating prediction result: {e}")
            return False
    
    def get_user_history(self, telegram_id: int, limit: int = 10) -> List[Dict]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                SELECT p.*, g.title, g.game_type, g.current_value, g.target_value
                FROM predictions p
                JOIN games g ON p.game_id = g.id
                WHERE p.user_id = ?
                ORDER BY p.created_at DESC
                LIMIT ?
                ''', (telegram_id, limit))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except sqlite3.Error as e:
            logging.error(f"Error getting user history: {e}")
            return []
    
    def get_leaderboard(self, limit: int = 10) -> List[Dict]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                SELECT username, first_name, total_winnings, won_games, total_games,
                       CASE WHEN total_games > 0 THEN ROUND((won_games * 100.0) / total_games, 1) ELSE 0 END as win_rate
                FROM users 
                WHERE total_games > 0
                ORDER BY total_winnings DESC, won_games DESC
                LIMIT ?
                ''', (limit,))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except sqlite3.Error as e:
            logging.error(f"Error getting leaderboard: {e}")
            return []
    
    def cleanup_old_games(self, days: int = 7) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cutoff_date = datetime.now() - timedelta(days=days)
                cursor.execute('''
                DELETE FROM games 
                WHERE end_time < ? AND status = 'ended'
                ''', (cutoff_date,))
                
                conn.commit()
                logging.info(f"Cleaned up {cursor.rowcount} old games")
                return True
                
        except sqlite3.Error as e:
            logging.error(f"Error cleaning up old games: {e}")
            return False