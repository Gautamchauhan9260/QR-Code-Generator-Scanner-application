"""SQLite persistence for QR Master."""

import csv
import sqlite3
from pathlib import Path


class DatabaseManager: # type: ignore
    def __init__(self, database_path=None):
        # ``database.db`` in the original project is actually a Python source
        # file, not a SQLite database, so keep runtime data in a distinct file.
        self.database_path = Path(database_path or Path(__file__).with_name("qr_history.db"))
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as connection:
            connection.execute("""CREATE TABLE IF NOT EXISTS qr_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                content TEXT NOT NULL,
                action_type TEXT NOT NULL,
                file_path TEXT)""")

    def add_record(self, content, action_type, file_path=None):
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO qr_history (content, action_type, file_path) VALUES (?, ?, ?)",
                (content, action_type, file_path))
            return cursor.lastrowid

    def get_all_records(self):
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT id, timestamp, content, action_type, file_path FROM qr_history ORDER BY id DESC").fetchall()
        return [tuple(row) for row in rows]

    def search_records(self, query):
        pattern = f"%{query}%"
        with self._connect() as connection:
            rows = connection.execute("""SELECT id, timestamp, content, action_type, file_path
                FROM qr_history WHERE content LIKE ? OR action_type LIKE ? ORDER BY id DESC""",
                (pattern, pattern)).fetchall()
        return [tuple(row) for row in rows]

    def delete_record(self, record_id):
        with self._connect() as connection:
            connection.execute("DELETE FROM qr_history WHERE id = ?", (record_id,))

    def clear_all_records(self):
        with self._connect() as connection:
            connection.execute("DELETE FROM qr_history")

    def get_statistics(self):
        with self._connect() as connection:
            generated = connection.execute(
                "SELECT COUNT(*) FROM qr_history WHERE action_type = 'Generated'").fetchone()[0]
            scanned = connection.execute(
                "SELECT COUNT(*) FROM qr_history WHERE action_type = 'Scanned'").fetchone()[0]
        return {"total_generated": generated, "total_scanned": scanned,
                "total_activities": generated + scanned}

    def export_to_csv(self, file_path):
        with open(file_path, "w", newline="", encoding="utf-8-sig") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(["ID", "Timestamp", "Content", "Action Type", "File Path"])
            writer.writerows(self.get_all_records())
        return True


"""
Database Module for QR Master
Handles all SQLite operations for storing and retrieving QR code history.
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Tuple, Optional
import csv


class DatabaseManager:
    """Manages SQLite database operations for QR Master application."""
    
    def __init__(self, db_path: str = "database/qr_history.db"):
        """
        Initialize database manager.
        
        Args:
            db_path (str): Path to the SQLite database file
        """
        self.db_path = db_path
        self._ensure_db_directory()
        self._init_database()
    
    def _ensure_db_directory(self) -> None:
        """Create database directory if it doesn't exist."""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
    
    def _init_database(self) -> None:
        """Initialize database with required tables."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create QR history table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS qr_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    content TEXT NOT NULL,
                    action_type TEXT NOT NULL,
                    file_path TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            raise Exception(f"Database initialization error: {e}")
    
    def add_record(self, content: str, action_type: str, file_path: Optional[str] = None) -> int:
        """
        Add a new record to the database.
        
        Args:
            content (str): The QR code content/data
            action_type (str): Type of action ('Generated' or 'Scanned')
            file_path (str, optional): Path to the saved QR code file
        
        Returns:
            int: ID of the inserted record
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO qr_history (date_time, content, action_type, file_path)
                VALUES (?, ?, ?, ?)
            ''', (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), content, action_type, file_path))
            
            record_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return record_id # type: ignore
        except sqlite3.Error as e:
            raise Exception(f"Error adding record: {e}")
    
    def get_all_records(self) -> List[Tuple]:
        """
        Retrieve all records from database.
        
        Returns:
            List[Tuple]: List of all records with (id, date_time, content, action_type, file_path)
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, date_time, content, action_type, file_path
                FROM qr_history
                ORDER BY date_time DESC
            ''')
            
            records = cursor.fetchall()
            conn.close()
            
            return records
        except sqlite3.Error as e:
            raise Exception(f"Error retrieving records: {e}")
    
    def get_record_by_id(self, record_id: int) -> Optional[Tuple]:
        """
        Retrieve a specific record by ID.
        
        Args:
            record_id (int): The ID of the record to retrieve
        
        Returns:
            Optional[Tuple]: Record data or None if not found
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, date_time, content, action_type, file_path
                FROM qr_history
                WHERE id = ?
            ''', (record_id,))
            
            record = cursor.fetchone()
            conn.close()
            
            return record
        except sqlite3.Error as e:
            raise Exception(f"Error retrieving record: {e}")
    
    def get_statistics(self) -> dict:
        """
        Get statistics about QR codes.
        
        Returns:
            dict: Statistics including total generated, total scanned, and recent activities
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get total generated
            cursor.execute('SELECT COUNT(*) FROM qr_history WHERE action_type = ?', ('Generated',))
            total_generated = cursor.fetchone()[0]
            
            # Get total scanned
            cursor.execute('SELECT COUNT(*) FROM qr_history WHERE action_type = ?', ('Scanned',))
            total_scanned = cursor.fetchone()[0]
            
            # Get recent activities (last 5)
            cursor.execute('''
                SELECT id, date_time, content, action_type
                FROM qr_history
                ORDER BY date_time DESC
                LIMIT 5
            ''')
            recent_activities = cursor.fetchall()
            
            conn.close()
            
            return {
                'total_generated': total_generated,
                'total_scanned': total_scanned,
                'recent_activities': recent_activities
            }
        except sqlite3.Error as e:
            raise Exception(f"Error getting statistics: {e}")
    
    def delete_record(self, record_id: int) -> bool:
        """
        Delete a specific record by ID.
        
        Args:
            record_id (int): The ID of the record to delete
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM qr_history WHERE id = ?', (record_id,))
            conn.commit()
            
            success = cursor.rowcount > 0
            conn.close()
            
            return success
        except sqlite3.Error as e:
            raise Exception(f"Error deleting record: {e}")
    
    def clear_all_records(self) -> bool:
        """
        Delete all records from the database.
        
        Returns:
            bool: True if successful
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM qr_history')
            conn.commit()
            conn.close()
            
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error clearing records: {e}")
    
    def export_to_csv(self, file_path: str) -> bool:
        """
        Export all records to a CSV file.
        
        Args:
            file_path (str): Path where to save the CSV file
        
        Returns:
            bool: True if successful
        """
        try:
            records = self.get_all_records()
            
            if not records:
                raise Exception("No records to export")
            
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['ID', 'Date & Time', 'Content', 'Action Type', 'File Path'])
                writer.writerows(records)
            
            return True
        except Exception as e:
            raise Exception(f"Error exporting to CSV: {e}")
    
    def search_records(self, query: str) -> List[Tuple]:
        """
        Search records by content.
        
        Args:
            query (str): Search query string
        
        Returns:
            List[Tuple]: Matching records
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, date_time, content, action_type, file_path
                FROM qr_history
                WHERE content LIKE ? OR action_type LIKE ?
                ORDER BY date_time DESC
            ''', (f'%{query}%', f'%{query}%'))
            
            records = cursor.fetchall()
            conn.close()
            
            return records
        except sqlite3.Error as e:
            raise Exception(f"Error searching records: {e}")