# Forum SPA - Single Page Application with Datadog APM

A modern single-page forum application built with Flask and vanilla JavaScript, featuring Datadog APM monitoring and special character validation that triggers errors.

## 🚀 Features

### Core Functionality
- **Single Page Application**: No page reloads, smooth user experience
- **Forum Posts**: Create, view, and delete forum posts
- **Comments**: Add comments to posts
- **Real-time Updates**: Dynamic content loading via REST API

### Special Character Validation
- **Automatic Validation**: All inputs are validated for special characters
- **Error Triggering**: Special characters (@, #, $, %, ^, &, *, etc.) trigger validation errors
- **User Feedback**: Clear error messages showing which characters are forbidden
- **Field-level Validation**: Identifies exactly which field contains forbidden characters

### Datadog APM Integration
- **Complete APM Tracing**: All API endpoints traced
- **Custom Metrics**: 
  - `forum.api.posts.list` - Post listing requests
  - `forum.posts.created` - Post creation attempts (success/validation_error)
  - `forum.comments.created` - Comment creation attempts
  - `forum.validation.errors` - Validation error tracking
  - `forum.errors.total` - Total error count by type
  - `forum.health_checks` - Health check status
- **Error Tracking**: Automatic error detection and reporting
- **Custom Tags**: Request details, validation status, error types

### Security Features
- **Input Validation**: Comprehensive validation on all user inputs
- **Security Headers**: XSS protection, content type options, frame options
- **Error Handling**: Graceful error handling with detailed logging

## 🛠 Technology Stack

- **Backend**: Flask 2.3.3, Python 3.8+
- **Database**: SQLAlchemy with SQLite (easily configurable for PostgreSQL)
- **Monitoring**: Datadog APM, ddtrace
- **Frontend**: Vanilla JavaScript, Bootstrap 5, Font Awesome
- **API**: RESTful API with JSON responses

## 📋 Prerequisites

- Python 3.8 or higher
- Datadog account (for APM monitoring)
- pip (Python package manager)

## 🔧 Installation & Setup

### 1. Clone and Setup Environment

```bash
# Navigate to the forum-spa directory
cd forum-spa

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your configuration
nano .env
```

### 3. Required Environment Variables

```bash
# Flask Configuration
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here

# Database
DATABASE_URL=sqlite:///forum.db

# Datadog Configuration
DD_SERVICE=forum-spa
DD_ENV=development
DD_VERSION=1.0.0
DD_TRACE_ENABLED=true
DD_LOGS_INJECTION=true
DD_API_KEY=your-datadog-api-key
DD_APP_KEY=your-datadog-app-key
```

### 4. Database Setup

```bash
# Initialize database with sample data
flask init-db
```

### 5. Run the Application

```bash
# Development mode
python app.py

# Or using Flask CLI
flask run

# The application will be available at http://localhost:5000
```

## 🎯 Testing Special Character Validation

The application will **error out** when special characters are entered. Try these examples:

### Forbidden Characters
```
@ # $ % ^ & * ( ) [ ] { } < > | \ / ~ `
```

### Test Cases

1. **Create a post with special characters in the title**:
   - Title: `Hello @ World`
   - Expected: Validation error showing "@" is not allowed

2. **Create a post with multiple special characters**:
   - Title: `Test #1 - Important!`
   - Expected: Validation error showing "#" is not allowed

3. **Add a comment with special characters**:
   - Content: `Great post! (Thanks)`
   - Expected: Validation error showing "(" is not allowed

4. **Valid post (no special characters)**:
   - Title: `Hello World`
   - Content: `This is a valid post`
   - Expected: Post created successfully

## 📊 Datadog APM Monitoring

### Custom Metrics Available

1. **API Request Metrics**:
   - `forum.api.posts.list` - Number of post list requests
   - `forum.api.posts.view` - Number of post detail views
   - `forum.api.posts.create` - Post creation attempts

2. **Validation Metrics**:
   - `forum.validation.errors` - Validation errors by field and character
   - `forum.posts.created` - Tagged with status (success/validation_error)
   - `forum.comments.created` - Tagged with status

3. **Error Metrics**:
   - `forum.errors.total` - Total errors by type
   - `forum.errors.internal_server_error` - 500 errors
   - `forum.api.errors` - API-specific errors

4. **Health Metrics**:
   - `forum.health_checks` - Health check status (healthy/unhealthy)

### Viewing in Datadog

1. **APM Traces**: Navigate to APM → Traces in Datadog
2. **Custom Metrics**: Navigate to Metrics → Explorer
3. **Error Tracking**: Navigate to APM → Error Tracking
4. **Service Map**: Navigate to APM → Service Map

### Custom Span Tags

Each request includes custom tags:
- `validation.error` - Whether validation failed
- `validation.field` - Which field failed validation
- `validation.forbidden_chars` - Which characters were found
- `post.id`, `comment.id` - Entity IDs
- `error.type`, `error.message` - Error details

## 📚 API Documentation

### Posts Endpoints

#### Get All Posts
```http
GET /api/posts
```

Response:
```json
{
  "success": true,
  "posts": [
    {
      "id": 1,
      "title": "Post Title",
      "content": "Post content",
      "author": "Author Name",
      "created_at": "2024-01-01T00:00:00",
      "comment_count": 5
    }
  ]
}
```

#### Create Post
```http
POST /api/posts
Content-Type: application/json

{
  "title": "Post Title",
  "content": "Post content",
  "author": "Author Name"
}
```

Success Response (201):
```json
{
  "success": true,
  "message": "Post created successfully",
  "post": { ... }
}
```

Validation Error Response (400):
```json
{
  "error": "Validation error",
  "message": "Special characters not allowed in title: @",
  "field": "title",
  "character": "@"
}
```

#### Get Post Details
```http
GET /api/posts/{post_id}
```

#### Delete Post
```http
DELETE /api/posts/{post_id}
```

### Comments Endpoints

#### Add Comment
```http
POST /api/posts/{post_id}/comments
Content-Type: application/json

{
  "content": "Comment content",
  "author": "Author Name"
}
```

### Health Check
```http
GET /api/health
```

## 🔍 How Special Character Validation Works

1. **Validation Layer**: `app/validators.py` contains validation logic
2. **Forbidden Characters**: Defined in `FORBIDDEN_CHARACTERS` list
3. **Validation Process**:
   - User submits form
   - Backend validates each field
   - If special character found → ValidationError raised
   - Error tracked in Datadog with custom metrics
   - User receives detailed error message
4. **Error Response**: Includes field name and specific character that caused the error

## 🧪 Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test
pytest tests/test_validators.py -v
```

## 📁 Project Structure

```
forum-spa/
├── app/
│   ├── __init__.py          # Flask app factory with Datadog APM
│   ├── models.py            # Database models (Post, Comment)
│   ├── routes.py            # API endpoints
│   └── validators.py        # Validation logic with error triggering
├── config/
│   └── config.py           # Configuration classes
├── templates/
│   └── index.html          # Single page application
├── static/                 # Static files (if needed)
├── app.py                  # Application entry point
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
└── README.md              # This file
```

## 🚀 Deployment

### Production Considerations

1. **Environment Variables**: Set all production environment variables
2. **Database**: Consider using PostgreSQL for production
3. **Gunicorn**: Use Gunicorn for production server
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```
4. **Datadog Agent**: Ensure Datadog Agent is running
5. **HTTPS**: Enable SSL/TLS in production

## 🎨 User Interface

The single page application features:
- **Modern Design**: Bootstrap 5 with custom styling
- **Responsive Layout**: Works on all device sizes
- **Real-time Feedback**: Immediate validation error display
- **Smooth Animations**: Error shake animations
- **Loading States**: Visual feedback during API calls
- **Modal Dialogs**: Post details and comments in modals

## 🔒 Security Features

- **Input Validation**: All inputs validated server-side
- **Security Headers**: XSS protection, content type options
- **Error Handling**: Secure error messages without exposing internals
- **CORS**: Configured for secure cross-origin requests

## 📈 Monitoring Dashboard

Recommended Datadog Dashboard Widgets:
1. **Validation Errors Over Time** - Line graph of `forum.validation.errors`
2. **Success vs Error Ratio** - Pie chart of post/comment creation status
3. **Top Forbidden Characters** - Bar chart grouped by character tag
4. **API Response Times** - Latency percentiles
5. **Error Rate** - Error count by type

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

- Check `/api/health` for system status
- Review Datadog dashboards for performance metrics
- Check application logs for detailed error information

---

**Built with ❤️ using Flask, monitored with Datadog APM, secured with validation**
