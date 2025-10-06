#!/usr/bin/env python3
"""
Forum SPA Application Entry Point
A single page forum application with Datadog APM monitoring and special character validation
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from app import create_app, db
from app.models import Post, Comment

# Create Flask application
app = create_app()

@app.shell_context_processor
def make_shell_context():
    """Make database models available in Flask shell"""
    return {
        'db': db,
        'Post': Post,
        'Comment': Comment
    }

@app.cli.command()
def init_db():
    """Initialize the database with sample data"""
    import click
    
    click.echo('Initializing database...')
    
    # Create all tables
    db.create_all()
    
    # Create sample posts
    sample_posts = [
        Post(
            title='Welcome to the Forum',
            content='This is a sample post to get you started. Feel free to create your own posts and comments!',
            author='Admin'
        ),
        Post(
            title='Forum Rules',
            content='Please be respectful to other users. No special characters are allowed in posts or comments for security reasons.',
            author='Moderator'
        )
    ]
    
    for post in sample_posts:
        db.session.add(post)
    
    try:
        db.session.commit()
        click.echo('Database initialized successfully!')
        click.echo(f'Created {len(sample_posts)} sample posts.')
    except Exception as e:
        db.session.rollback()
        click.echo(f'Error initializing database: {e}')

if __name__ == '__main__':
    app.run(
        host=os.environ.get('HOST', '0.0.0.0'),
        port=int(os.environ.get('PORT', 5000)),
        debug=os.environ.get('FLASK_ENV') == 'development'
    )
