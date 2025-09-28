# Telegram to Facebook AI News Bot

## Overview

This is an automated Telegram bot that fetches AI-related news articles, translates them to Arabic, generates relevant images, and publishes them to Facebook. The bot provides an admin interface through Telegram for managing content, scheduling posts, and monitoring published articles. It integrates multiple APIs to create a complete content automation pipeline from news collection to social media publishing.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Bot Architecture
- **Telegram Bot Framework**: Built using `python-telegram-bot` library for handling user interactions
- **Command-based Interface**: Implements command handlers (`/start`, `/test`, `/help`) and callback query handlers for inline keyboards
- **Admin-only Access**: Bot functionality restricted to a specific admin chat ID for security
- **Asynchronous Processing**: Uses async/await patterns for non-blocking operations

### Content Pipeline
- **News Fetching**: Integrates with NewsAPI to fetch recent AI-related articles using specific keywords
- **Content Translation**: Uses Google Gemini API (via REST) to translate English articles to Arabic
- **Image Generation**: Searches Unsplash API for relevant images based on article keywords with fallback options
- **Content Enhancement**: Processes and optimizes content for social media posting

### Data Storage
- **SQLite Database**: Local database storage for articles and bot settings
- **Article Tracking**: Prevents duplicate posting by storing published article URLs
- **Settings Management**: Stores configuration and bot preferences

### Publishing System
- **Facebook Integration**: Uses Facebook Graph API to publish posts with text and images
- **Dual Post Types**: Supports both text-only and photo posts with links
- **Error Handling**: Comprehensive error handling and logging for failed publications

### Scheduling System
- **APScheduler**: Implements automated posting at configurable intervals
- **Flexible Timing**: Supports both interval-based and cron-based scheduling
- **Manual Override**: Admin can trigger immediate posts alongside scheduled ones

### Configuration Management
- **Environment Variables**: All API keys and sensitive data managed through environment variables
- **Replit Secrets**: Designed to work with Replit's secret management system
- **Configurable Intervals**: Posting frequency adjustable through environment variables

## External Dependencies

### APIs and Services
- **NewsAPI**: Fetches AI-related news articles with filtering and pagination
- **Google Gemini API**: Provides text translation and content enhancement services
- **Unsplash API**: Searches and retrieves high-quality images for articles
- **Facebook Graph API**: Publishes content to Facebook pages using page access tokens
- **Telegram Bot API**: Handles all bot interactions and messaging

### Python Libraries
- **python-telegram-bot**: Core Telegram bot functionality and handlers
- **requests**: HTTP client for API communications
- **apscheduler**: Job scheduling and automation
- **sqlite3**: Built-in database management (no external dependency)
- **logging**: Built-in logging and error tracking

### Infrastructure
- **Replit Environment**: Designed for deployment on Replit platform
- **Environment Variables**: Secure configuration through Replit secrets
- **File Storage**: Local SQLite database for data persistence
- **Async Runtime**: Built for Python 3.12+ with asyncio support