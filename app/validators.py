import re
from flask import current_app
from ddtrace import tracer
import datadog

# Special characters that will trigger errors
FORBIDDEN_CHARACTERS = ['@', '#', '$', '%', '^', '&', '*', '(', ')', '[', ']', '{', '}', '<', '>', '|', '\\', '/', '~', '`']

class ValidationError(Exception):
    """Custom validation error exception"""
    def __init__(self, message, field=None, character=None):
        self.message = message
        self.field = field
        self.character = character
        super().__init__(self.message)

def validate_no_special_characters(text, field_name="text"):
    """
    Validate that text doesn't contain special characters.
    Raises ValidationError if special characters are found.
    
    Args:
        text (str): Text to validate
        field_name (str): Name of the field being validated
        
    Returns:
        bool: True if validation passes
        
    Raises:
        ValidationError: If special characters are found
    """
    if not text:
        raise ValidationError(f"{field_name} cannot be empty", field=field_name)
    
    # Check for forbidden special characters
    found_characters = []
    for char in FORBIDDEN_CHARACTERS:
        if char in text:
            found_characters.append(char)
    
    if found_characters:
        error_msg = f"Special characters not allowed in {field_name}: {', '.join(found_characters)}"
        
        # Track validation errors in Datadog
        if current_app and current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment(
                'forum.validation.errors',
                tags=[
                    f'field:{field_name}',
                    f'error_type:special_characters',
                    f'character_count:{len(found_characters)}'
                ]
            )
            
            # Add error details to current span
            span = tracer.current_span()
            if span:
                span.set_tag('validation.error', True)
                span.set_tag('validation.field', field_name)
                span.set_tag('validation.forbidden_chars', ','.join(found_characters))
                span.set_tag('error.type', 'ValidationError')
                span.set_tag('error.message', error_msg)
        
        raise ValidationError(
            error_msg,
            field=field_name,
            character=found_characters[0]
        )
    
    return True

def validate_post_data(data):
    """
    Validate post data including title, content, and author.
    
    Args:
        data (dict): Post data to validate
        
    Returns:
        dict: Validated data
        
    Raises:
        ValidationError: If validation fails
    """
    errors = []
    
    # Validate required fields
    if 'title' not in data or not data['title'].strip():
        errors.append("Title is required")
    
    if 'content' not in data or not data['content'].strip():
        errors.append("Content is required")
    
    if 'author' not in data or not data['author'].strip():
        errors.append("Author is required")
    
    if errors:
        raise ValidationError("; ".join(errors))
    
    # Validate no special characters in each field
    try:
        validate_no_special_characters(data['title'], 'title')
        validate_no_special_characters(data['content'], 'content')
        validate_no_special_characters(data['author'], 'author')
    except ValidationError as e:
        # Re-raise with additional context
        raise e
    
    # Validate length constraints
    if len(data['title']) > 200:
        raise ValidationError("Title must be 200 characters or less", field='title')
    
    if len(data['author']) > 100:
        raise ValidationError("Author name must be 100 characters or less", field='author')
    
    return {
        'title': data['title'].strip(),
        'content': data['content'].strip(),
        'author': data['author'].strip()
    }

def validate_comment_data(data):
    """
    Validate comment data including content and author.
    
    Args:
        data (dict): Comment data to validate
        
    Returns:
        dict: Validated data
        
    Raises:
        ValidationError: If validation fails
    """
    errors = []
    
    # Validate required fields
    if 'content' not in data or not data['content'].strip():
        errors.append("Comment content is required")
    
    if 'author' not in data or not data['author'].strip():
        errors.append("Author is required")
    
    if errors:
        raise ValidationError("; ".join(errors))
    
    # Validate no special characters
    try:
        validate_no_special_characters(data['content'], 'comment content')
        validate_no_special_characters(data['author'], 'author')
    except ValidationError as e:
        raise e
    
    # Validate length constraints
    if len(data['author']) > 100:
        raise ValidationError("Author name must be 100 characters or less", field='author')
    
    return {
        'content': data['content'].strip(),
        'author': data['author'].strip()
    }
