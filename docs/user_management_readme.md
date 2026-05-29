# User Management System - LibTracker

## Overview

The User Management system provides a comprehensive, elegant interface for managing users in the LibTracker application. It features a modern, card-based UI design with real-time statistics, advanced filtering, and full CRUD operations.

## Features

### 🎨 Elegant UI Design
- **Modern Card Interface**: Statistics displayed in elegant cards with color-coded icons
- **Responsive Layout**: Clean, professional layout with proper spacing and visual hierarchy
- **Color-Coded Roles**: Visual distinction between Admin (red), Staff (orange), and Member (green) roles
- **Smooth Interactions**: Hover effects and visual feedback for all interactive elements

### 📊 Real-Time Statistics
- **Total Users**: Live count of all registered users
- **Role Distribution**: Separate counts for Admins, Staff, and Members
- **Visual Indicators**: Color-coded cards with appropriate icons for each user type

### 🔍 Advanced Search & Filtering
- **Real-Time Search**: Instant search by name or email address
- **Role-Based Filtering**: Filter users by role (All, Admin, Staff, Member)
- **Combined Filters**: Search and role filters work together seamlessly

### 👥 Complete User Management
- **Add New Users**: Elegant dialog with form validation
- **Edit Existing Users**: Update user information with pre-populated forms
- **Delete Users**: Confirmation dialog with safety checks
- **View User Details**: Comprehensive table view with all user information

### 🗃️ Database Integration
- **MySQL Integration**: Full database connectivity with error handling
- **Demo Mode**: Fallback to mock data when database is unavailable
- **CRUD Operations**: Complete Create, Read, Update, Delete functionality
- **Data Validation**: Email format validation and required field checks

## UI Components

### UserCard Class
A custom card widget that displays statistics with:
- Color-coded borders and icons
- Large numeric displays
- Descriptive subtitles
- Responsive design

### UserFormDialog Class
A modal dialog for adding/editing users featuring:
- Form validation
- Styled input fields
- Role selection dropdown
- Professional button styling

### UserManagementPage Class
The main page widget providing:
- Header with title and description
- Statistics dashboard
- Action buttons (Add, Refresh, Export)
- Search and filter controls
- Data table with action buttons

## Technical Implementation

### Technologies Used
- **PyQt6**: Modern GUI framework
- **MySQL**: Database backend with PyMySQL connector
- **CSS Styling**: Advanced styling for professional appearance
- **MVC Pattern**: Clean separation of concerns

### Database Schema
```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    role ENUM('Member', 'Staff', 'Admin') NOT NULL DEFAULT 'Member',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Key Features Implementation

#### Statistics Cards
- Real-time updates when data changes
- Color-coded visual elements
- Responsive card layout

#### Search & Filtering
- Case-insensitive search
- Multiple field searching (name, email)
- Combined search and role filtering
- Real-time table updates

#### Form Validation
- Required field validation
- Email format checking
- User feedback with message boxes
- Prevention of invalid submissions

#### Database Operations
- Graceful error handling
- Transaction safety
- Connection management
- Fallback to demo mode

## Usage

### Navigation
1. Open LibTracker Admin Panel
2. Click "User Management" in the sidebar
3. Access all user management features from the main interface

### Adding Users
1. Click "Add New User" button
2. Fill in the form (Name, Email, Role)
3. Click "OK" to save
4. Success confirmation will appear

### Editing Users
1. Click "Edit" button in the Actions column
2. Modify the desired fields
3. Click "OK" to save changes
4. Updates will be reflected immediately

### Deleting Users
1. Click "Del" button in the Actions column
2. Confirm deletion in the dialog
3. User will be permanently removed

### Searching & Filtering
1. Use the search box to find specific users
2. Select role filter to view specific user types
3. Clear search/filter to show all users

## Styling & Design

### Color Scheme
- **Primary Blue**: #3498db (buttons, accents)
- **Success Green**: #27ae60 (add buttons, members)
- **Warning Orange**: #f39c12 (staff, export)
- **Danger Red**: #e74c3c (admin, delete)
- **Neutral Gray**: #f8f9fa (background)

### Typography
- **Primary Font**: Segoe UI, Arial, sans-serif
- **Heading Size**: 28px bold for main title
- **Body Text**: 13px for table content
- **Card Values**: 28px bold for statistics

### Visual Hierarchy
- Clear distinction between sections
- Consistent spacing and margins
- Proper contrast ratios
- Intuitive button placement

## Error Handling

### Database Errors
- Connection failure gracefully handled
- Informative error messages displayed
- Automatic fallback to demo mode
- User-friendly error dialogs

### Validation Errors
- Real-time form validation
- Clear error messages
- Prevention of invalid data submission
- User guidance for corrections

### System Errors
- Graceful degradation
- Error logging for debugging
- User notification without technical details
- Recovery suggestions when possible

## Future Enhancements

### Planned Features
- **CSV Export**: Export user data to spreadsheet
- **Bulk Operations**: Select multiple users for batch actions
- **Advanced Permissions**: Granular permission management
- **User Activity Logs**: Track user actions and changes
- **Profile Pictures**: User avatar support
- **Password Management**: Password reset functionality

### Technical Improvements
- **Pagination**: Handle large user datasets
- **Caching**: Improve performance with data caching
- **Real-time Updates**: Live updates across multiple clients
- **Audit Trail**: Complete change history tracking

## Installation & Setup

### Requirements
- Python 3.9+
- PyQt6
- PyMySQL
- MySQL Server

### Database Setup
1. Create MySQL database: `libtracker`
2. Run the application - tables will be created automatically
3. Sample users will be added on first run

### Running the Application
```bash
python admin_window.py
```
or
```bash
python user_management_page.py  # Standalone mode
```

## Integration

The User Management system is fully integrated into the LibTracker admin panel:
- Accessible via sidebar navigation
- Consistent styling with other modules
- Shared database connection
- Common error handling patterns

This creates a seamless user experience while maintaining modular, maintainable code.