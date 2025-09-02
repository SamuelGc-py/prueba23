# TravelExplore Tourism Website

## Overview

TravelExplore is a Flask-based tourism website that provides premium travel services with a dual-user system. The platform serves both regular customers seeking travel experiences and employees managing the tourism operations. It features user authentication, role-based access control, and subscription-based service tiers (basic and premium plans).

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Framework
- **Flask Application**: Uses Flask as the primary web framework with modular structure
- **Database Layer**: SQLAlchemy ORM with SQLite as default database (configurable via DATABASE_URL environment variable)
- **Authentication**: Flask-Login for session management with dual user types (customers and employees)
- **Security**: Werkzeug password hashing and secure session management

### Database Design
- **User Model**: Stores customer information with subscription plans (basic/premium), email, username, and authentication data
- **Employee Model**: Separate model for staff access with role-based permissions (employee/admin)
- **Dual Authentication System**: Single user loader handles both user types for flexible authentication

### Frontend Architecture
- **Template Engine**: Jinja2 templating with Bootstrap 5 dark theme
- **Responsive Design**: Mobile-first approach using Bootstrap grid system
- **User Interface**: Role-specific dashboards for customers and employees
- **Static Assets**: CSS animations and JavaScript for enhanced user experience

### Application Structure
- **Modular Organization**: Separate files for models, routes, and application configuration
- **Environment Configuration**: Database URL and session secrets via environment variables
- **Production Ready**: ProxyFix middleware for deployment behind reverse proxies

### Security Features
- **Password Protection**: Secure password hashing using Werkzeug
- **Session Management**: Flask-Login integration with user state persistence
- **Access Control**: Role-based routing with login requirements
- **Account Status**: User activation/deactivation capability

## External Dependencies

### Core Framework Dependencies
- **Flask**: Web application framework
- **Flask-SQLAlchemy**: Database ORM integration
- **Flask-Login**: User session management
- **Werkzeug**: WSGI utilities and security functions

### Frontend Dependencies
- **Bootstrap 5**: CSS framework with dark theme support (CDN)
- **Font Awesome 6**: Icon library for UI elements (CDN)
- **Bootstrap JavaScript**: Interactive components and form validation

### Database
- **SQLite**: Default database for development (configurable to other databases via environment variables)
- **Connection Pooling**: Configured with pool recycling and pre-ping for reliability

### Development Tools
- **Debug Mode**: Enabled for development with detailed error reporting
- **Logging**: Configured debug-level logging for troubleshooting