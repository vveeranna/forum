import os
from flask import Flask
from flask_cors import CORS

# Datadog APM imports
from ddtrace import patch_all, tracer
from ddtrace.contrib.flask import TraceMiddleware
import datadog

from app.models import db

def create_app(config_name=None):
    """Application factory pattern"""
    app = Flask(__name__, 
                static_folder='../static',
                template_folder='../templates')
    
    # Load configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    from config.config import config
    app.config.from_object(config[config_name])
    
    # Initialize Datadog APM
    if app.config.get('DD_TRACE_ENABLED', True):
        # Patch all supported libraries
        patch_all()
        
        # Initialize Datadog tracer
        tracer.configure(
            hostname=os.environ.get('DD_AGENT_HOST', 'localhost'),
            port=int(os.environ.get('DD_AGENT_PORT', 8126)),
        )
        
        # Initialize Datadog API client
        datadog.initialize(
            api_key=os.environ.get('DD_API_KEY'),
            app_key=os.environ.get('DD_APP_KEY'),
        )
        
        # Add Flask tracing middleware
        TraceMiddleware(app, tracer, service=app.config.get('DD_SERVICE', 'forum-spa'))
    
    # Initialize extensions
    db.init_app(app)
    CORS(app)
    
    # Register blueprints
    from app.routes import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Register main route
    @app.route('/')
    def index():
        from flask import render_template
        return render_template('index.html')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        from flask import jsonify
        return jsonify({'error': 'Not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        from flask import jsonify
        db.session.rollback()
        
        # Track errors in Datadog
        if app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.errors.internal_server_error')
        
        return jsonify({'error': 'Internal server error'}), 500
    
    # Custom error handler for validation errors
    @app.errorhandler(Exception)
    def handle_exception(error):
        from flask import jsonify, request
        from app.validators import ValidationError
        
        # Track all errors in Datadog
        if app.config.get('DD_TRACE_ENABLED', True):
            error_type = type(error).__name__
            datadog.statsd.increment('forum.errors.total', tags=[f'error_type:{error_type}'])
            
            span = tracer.current_span()
            if span:
                span.set_tag('error', True)
                span.set_tag('error.type', error_type)
                span.set_tag('error.message', str(error))
        
        # Handle validation errors specifically
        if isinstance(error, ValidationError):
            return jsonify({
                'error': 'Validation error',
                'message': error.message,
                'field': error.field,
                'character': error.character
            }), 400
        
        # Handle other errors
        app.logger.error(f'Unhandled exception: {error}')
        return jsonify({'error': 'An unexpected error occurred'}), 500
    
    # Security headers
    @app.after_request
    def security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        return response
    
    # Custom Datadog metrics
    @app.before_request
    def before_request():
        if app.config.get('DD_TRACE_ENABLED', True):
            from flask import request
            # Track request metrics
            datadog.statsd.increment('forum.requests.total', tags=[f'method:{request.method}'])
            
            # Add custom tags to traces
            span = tracer.current_span()
            if span:
                span.set_tag('http.url', request.url)
                span.set_tag('http.method', request.method)
    
    return app
