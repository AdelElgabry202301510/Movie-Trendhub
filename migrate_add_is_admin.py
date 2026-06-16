"""
Database migration script to add is_admin column to existing users table.

This script adds the is_admin column to the users table while preserving
existing data. Use this if you have an existing database and want to keep
all your data while adding the admin feature.

Usage:
  python migrate_add_is_admin.py

The script will:
1. Check if the is_admin column already exists
2. If not, add it with default value FALSE for all existing users
3. Display confirmation message
"""

import sqlite3
import sys
from pathlib import Path

def migrate_database():
    """Add is_admin column to users table if it doesn't exist"""
    
    # Path to database
    db_path = Path('instance/database.db')
    
    if not db_path.exists():
        print('✗ Database not found at instance/database.db')
        print('  The database will be created automatically when you run the app.')
        return
    
    try:
        # Connect to database
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Check if column already exists
        cursor.execute("PRAGMA table_info(users)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'is_admin' in columns:
            print('✓ Column is_admin already exists in users table')
            conn.close()
            return
        
        # Add the is_admin column
        print('✓ Adding is_admin column to users table...')
        cursor.execute("""
            ALTER TABLE users 
            ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT 0
        """)
        
        conn.commit()
        print('✓ Migration successful!')
        print('  is_admin column added to all users')
        print('  Default value: FALSE (set to TRUE for admin users)')
        
        # Show user count
        cursor.execute('SELECT COUNT(*) FROM users')
        user_count = cursor.fetchone()[0]
        print(f'  Total users: {user_count}')
        
        conn.close()
        
    except sqlite3.OperationalError as e:
        print(f'✗ Database error: {e}')
        sys.exit(1)
    except Exception as e:
        print(f'✗ Unexpected error: {e}')
        sys.exit(1)

if __name__ == '__main__':
    print('================================================================================')
    print('Database Migration: Add is_admin Column to Users Table')
    print('================================================================================')
    print()
    
    migrate_database()
    
    print()
    print('Next steps:')
    print('1. Run: python create_admin.py')
    print('2. Or update specific users: UPDATE users SET is_admin=1 WHERE id=<user_id>')
    print('================================================================================')
