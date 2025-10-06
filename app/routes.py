from flask import Blueprint, request, jsonify, current_app
from ddtrace import tracer
import datadog

from app.models import db, Post, Comment
from app.validators import validate_post_data, validate_comment_data, ValidationError

api_bp = Blueprint('api', __name__)

@api_bp.route('/posts', methods=['GET'])
@tracer.wrap('api.posts.list')
def get_posts():
    """Get all forum posts"""
    try:
        posts = Post.query.order_by(Post.created_at.desc()).all()
        
        # Track metrics
        if current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.api.posts.list')
            datadog.statsd.histogram('forum.posts.count', len(posts))
            
            span = tracer.current_span()
            if span:
                span.set_tag('posts.count', len(posts))
        
        return jsonify({
            'success': True,
            'posts': [post.to_dict() for post in posts]
        }), 200
        
    except Exception as e:
        current_app.logger.error(f'Error fetching posts: {e}')
        
        if current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.api.errors', tags=['endpoint:get_posts'])
        
        return jsonify({'error': 'Failed to fetch posts'}), 500

@api_bp.route('/posts', methods=['POST'])
@tracer.wrap('api.posts.create')
def create_post():
    """Create a new forum post"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate data (will raise ValidationError if special characters found)
        validated_data = validate_post_data(data)
        
        # Create new post
        post = Post(
            title=validated_data['title'],
            content=validated_data['content'],
            author=validated_data['author']
        )
        
        db.session.add(post)
        db.session.commit()
        
        # Track successful post creation
        if current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.posts.created', tags=['status:success'])
            
            span = tracer.current_span()
            if span:
                span.set_tag('post.id', post.id)
                span.set_tag('post.author', post.author)
                span.set_tag('validation.passed', True)
        
        return jsonify({
            'success': True,
            'message': 'Post created successfully',
            'post': post.to_dict()
        }), 201
        
    except ValidationError as e:
        # Validation error - special characters detected
        if current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.posts.created', tags=['status:validation_error'])
            
            span = tracer.current_span()
            if span:
                span.set_tag('validation.passed', False)
                span.set_tag('validation.error', e.message)
                span.set_tag('error', True)
        
        return jsonify({
            'error': 'Validation error',
            'message': e.message,
            'field': e.field,
            'character': e.character
        }), 400
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Error creating post: {e}')
        
        if current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.api.errors', tags=['endpoint:create_post'])
        
        return jsonify({'error': 'Failed to create post'}), 500

@api_bp.route('/posts/<int:post_id>', methods=['GET'])
@tracer.wrap('api.posts.get')
def get_post(post_id):
    """Get a specific post with comments"""
    try:
        post = Post.query.get_or_404(post_id)
        
        # Get comments for this post
        comments = Comment.query.filter_by(post_id=post_id).order_by(Comment.created_at.asc()).all()
        
        # Track metrics
        if current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.api.posts.view', tags=[f'post_id:{post_id}'])
            
            span = tracer.current_span()
            if span:
                span.set_tag('post.id', post_id)
                span.set_tag('comments.count', len(comments))
        
        post_data = post.to_dict()
        post_data['comments'] = [comment.to_dict() for comment in comments]
        
        return jsonify({
            'success': True,
            'post': post_data
        }), 200
        
    except Exception as e:
        current_app.logger.error(f'Error fetching post {post_id}: {e}')
        
        if current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.api.errors', tags=['endpoint:get_post'])
        
        return jsonify({'error': 'Failed to fetch post'}), 500

@api_bp.route('/posts/<int:post_id>', methods=['DELETE'])
@tracer.wrap('api.posts.delete')
def delete_post(post_id):
    """Delete a post"""
    try:
        post = Post.query.get_or_404(post_id)
        
        db.session.delete(post)
        db.session.commit()
        
        # Track deletion
        if current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.posts.deleted')
            
            span = tracer.current_span()
            if span:
                span.set_tag('post.id', post_id)
        
        return jsonify({
            'success': True,
            'message': 'Post deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Error deleting post {post_id}: {e}')
        
        if current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.api.errors', tags=['endpoint:delete_post'])
        
        return jsonify({'error': 'Failed to delete post'}), 500

@api_bp.route('/posts/<int:post_id>/comments', methods=['POST'])
@tracer.wrap('api.comments.create')
def create_comment(post_id):
    """Add a comment to a post"""
    try:
        # Check if post exists
        post = Post.query.get_or_404(post_id)
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate comment data (will raise ValidationError if special characters found)
        validated_data = validate_comment_data(data)
        
        # Create new comment
        comment = Comment(
            content=validated_data['content'],
            author=validated_data['author'],
            post_id=post_id
        )
        
        db.session.add(comment)
        db.session.commit()
        
        # Track successful comment creation
        if current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.comments.created', tags=['status:success'])
            
            span = tracer.current_span()
            if span:
                span.set_tag('comment.id', comment.id)
                span.set_tag('comment.post_id', post_id)
                span.set_tag('validation.passed', True)
        
        return jsonify({
            'success': True,
            'message': 'Comment added successfully',
            'comment': comment.to_dict()
        }), 201
        
    except ValidationError as e:
        # Validation error - special characters detected
        if current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.comments.created', tags=['status:validation_error'])
            
            span = tracer.current_span()
            if span:
                span.set_tag('validation.passed', False)
                span.set_tag('validation.error', e.message)
                span.set_tag('error', True)
        
        return jsonify({
            'error': 'Validation error',
            'message': e.message,
            'field': e.field,
            'character': e.character
        }), 400
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Error creating comment: {e}')
        
        if current_app.config.get('DD_TRACE_ENABLED', True):
            datadog.statsd.increment('forum.api.errors', tags=['endpoint:create_comment'])
        
        return jsonify({'error': 'Failed to create comment'}), 500

@api_bp.route('/health', methods=['GET'])
@tracer.wrap('api.health')
def health_check():
    """Health check endpoint"""
    from datetime import datetime
    
    try:
        # Test database connection
        db.session.execute('SELECT 1')
        db_status = 'healthy'
    except Exception as e:
        db_status = 'unhealthy'
    
    health_data = {
        'status': 'healthy' if db_status == 'healthy' else 'unhealthy',
        'timestamp': datetime.utcnow().isoformat(),
        'database': db_status,
        'version': current_app.config.get('DD_VERSION', '1.0.0'),
        'service': current_app.config.get('DD_SERVICE', 'forum-spa')
    }
    
    # Track health checks
    if current_app.config.get('DD_TRACE_ENABLED', True):
        status_tag = 'healthy' if db_status == 'healthy' else 'unhealthy'
        datadog.statsd.increment('forum.health_checks', tags=[f'status:{status_tag}'])
    
    status_code = 200 if db_status == 'healthy' else 503
    return jsonify(health_data), status_code
