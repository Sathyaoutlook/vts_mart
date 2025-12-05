# InstaMart - Two-Zone Authentication Dashboard

A fully responsive Django-based authentication system featuring a dual-zone design for **Customers** and **Vendors** with distinct approval workflows.

## 🎯 Features

### Customer Zone
- **Instant Registration**: Customers can register and login immediately without approval
- **Auto-Login**: Users are automatically logged in after registration
- **Customer Dashboard**: Access to customer-specific features
- **Social Login Options**: Google, Apple, Facebook integration (placeholders ready)

### Vendor Zone
- **Application-Based Registration**: Vendors must apply with detailed business information
- **Pending Status**: Applications show "Application Pending" notice until admin approval
- **Admin Approval System**: Admins can approve/reject vendor applications via Django admin
- **Protected Access**: Vendors can only login after admin approval
- **Vendor Dashboard**: Full business management interface with approved status badge

## 📋 Project Structure

```
instamart/
├── accounts/                    # Authentication app
│   ├── migrations/
│   ├── admin.py                # Admin customization for users & vendors
│   ├── forms.py                # Registration and login forms
│   ├── models.py               # User and VendorProfile models
│   ├── urls.py                 # App URL routing
│   └── views.py                # Authentication views
├── core/                        # Main app (for future extensions)
├── instamart_config/           # Project configuration
│   ├── settings.py             # Django settings
│   ├── urls.py                 # Project URL routing
│   └── wsgi.py
├── templates/                  # HTML templates
│   ├── base.html              # Base template
│   └── accounts/
│       ├── dashboard.html                    # Main dashboard (dual-zone)
│       ├── customer_login.html              # Customer login
│       ├── customer_register.html           # Customer registration
│       ├── customer_dashboard.html          # Customer dashboard
│       ├── vendor_login.html                # Vendor login
│       ├── vendor_register.html             # Vendor registration
│       ├── vendor_dashboard.html            # Vendor dashboard (approved only)
│       └── vendor_pending.html              # Vendor pending approval status
├── static/
│   └── css/
│       └── style.css           # Global styles
├── manage.py
└── db.sqlite3                  # Database (SQLite for development)
```

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.8+
- pip
- Virtual environment (recommended)

### 2. Installation

```bash
# Navigate to project directory
cd B:\intership-works\instamart

# Activate virtual environment (if using Windows PowerShell)
.\venv\Scripts\Activate

# Create superuser (already done: admin/admin@instamart.com/admin123)
python manage.py createsuperuser

# Run migrations (already done)
python manage.py migrate

# Start development server
python manage.py runserver
```

### 3. Access the Application

**Main Dashboard**: http://127.0.0.1:8000/
- **Customer Zone**: Login/Register options
- **Vendor Zone**: Shows "Application Pending" notice and registration options

**Customer Endpoints**:
- Register: http://127.0.0.1:8000/customer/register/
- Login: http://127.0.0.1:8000/customer/login/
- Dashboard: http://127.0.0.1:8000/customer/dashboard/

**Vendor Endpoints**:
- Register: http://127.0.0.1:8000/vendor/register/
- Login: http://127.0.0.1:8000/vendor/login/
- Pending: http://127.0.0.1:8000/vendor/pending/
- Dashboard: http://127.0.0.1:8000/vendor/dashboard/

**Admin Panel**: http://127.0.0.1:8000/admin/
- Username: `admin`
- Password: `admin123`

## 🔐 Authentication Flow

### Customer Flow
```
Register → Auto-Login → Customer Dashboard ✓
```

### Vendor Flow
```
Register → Pending Status → Admin Approval → Vendor Dashboard ✓
```

## 📊 Database Models

### User Model
Custom user model extending Django's AbstractUser with role-based access:
- **Fields**: username, email, first_name, last_name, phone, role (customer/vendor)
- **Role Options**: 'customer' (instant access), 'vendor' (requires approval)

### VendorProfile Model
Vendor-specific information with approval workflow:
- **Fields**: 
  - Company information (name, business type, tax ID)
  - Contact (phone)
  - Address (address, city, state, postal code)
  - Approval status (pending/approved/rejected)
  - Timestamps (created_at, updated_at, approved_at)

## 🎨 UI/UX Design Features

### Responsive Design
- **Desktop (≥992px)**: Two-column layout with Customer Zone and Vendor Zone side by side
- **Tablet (576-991px)**: Stacked layout with both zones visible
- **Mobile (<576px)**: Full-width, optimized touch interface

### Color Scheme
- **Customer Zone**: Blue gradient (#64B5F6 → #42A5F5)
- **Vendor Zone**: Purple/Dark blue gradient (#3949AB → #283593)
- **Pending Status**: Orange/Warning color (#FFB74D)
- **Success**: Green (#4CAF50)
- **Background**: Dark gradient (#1a1a2e → #16213e) with network animation

### Visual Elements
- Gradient backgrounds with network node animations
- Smooth transitions and hover effects
- Card-based layouts with shadows and backdrop blur
- Bootstrap 5 integration for responsive components
- Font Awesome icons for visual clarity

## 👤 Admin Features

### User Management
- View all users with their roles
- Filter by role (customer/vendor) or status
- Search by username or email
- View registration timestamps
- Manage user permissions

### Vendor Approval System
- **List View**: See all vendor applications with approval status
- **Bulk Actions**: 
  - ✅ Approve multiple vendors at once
  - ❌ Reject multiple vendors at once
- **Status Badges**: Color-coded status indicators
- **Detailed View**: Full business information and address
- **Filtering**: By approval status, city, or date
- **Search**: By company name, tax ID, or user email

### Custom Admin Actions
```python
# Approve selected vendors
Admin Action: "Approve selected vendors"

# Reject selected vendors
Admin Action: "Reject selected vendors"
```

## 🔄 Workflow: Vendor Approval

1. **Vendor Registers**
   - Fills out comprehensive registration form
   - Account created with `approval_status = 'pending'`
   - Redirected to pending status page

2. **Pending Status**
   - Shows timeline of process
   - Displays info boxes about email notifications
   - Typical approval: 24-48 hours
   - Vendor cannot login during this period

3. **Admin Approves**
   - Admin goes to `/admin/`
   - Navigates to "Vendor Profiles"
   - Selects pending vendors
   - Clicks "Approve selected vendors" action
   - System updates `approval_status = 'approved'` and sets `approved_at`

4. **Vendor Can Now Login**
   - Vendor visits `/vendor/login/`
   - Enters credentials
   - System verifies approval status
   - Login succeeds if approved ✓
   - Shows message if still pending ✗

5. **Access Vendor Dashboard**
   - Displays company information
   - Shows approval confirmation badge
   - Access to stats and management features

## 🔐 Security Features

- **Password Hashing**: Django's default PBKDF2 algorithm
- **CSRF Protection**: Enabled on all forms
- **Session Management**: Secure session cookies
- **Permission-Based Access**: Login_required decorators on protected views
- **Role-Based Routing**: Redirect non-vendors away from vendor pages
- **Validation**: Form validation on both client and server side

## 📱 Form Validation

### Customer Registration
- Username uniqueness check
- Email format validation
- Password confirmation match
- All fields required

### Customer Login
- Username/Email validation
- Password verification
- Role verification (customer only)

### Vendor Registration
- All customer fields
- Additional business fields required
- Tax ID uniqueness check
- Address information validation

### Vendor Login
- Vendor-specific authentication
- Approval status check
- Pending status notification

## 🎯 Test Scenarios

### Test Customer Workflow
```
1. Go to http://127.0.0.1:8000/
2. Click "Customer Register"
3. Fill in form (all fields required)
4. Click "Create Account"
5. Should auto-login and see dashboard ✓
```

### Test Vendor Workflow
```
1. Go to http://127.0.0.1:8000/
2. Click "Register as Vendor"
3. Fill in all personal & business info
4. Click "Submit Application"
5. Should see pending status page
6. Go to admin and approve vendor
7. Vendor should now be able to login ✓
```

### Test Vendor Approval
```
1. Admin login: http://127.0.0.1:8000/admin/
2. Navigate to "Vendor Profiles"
3. Select pending vendors
4. Choose "Approve selected vendors"
5. Confirm action ✓
6. Vendor can now login ✓
```

## 🛠 Customization Guide

### Modify Colors
Edit `templates/accounts/*.html` style sections or `static/css/style.css`

### Add Custom Fields to VendorProfile
1. Edit `accounts/models.py`
2. Add field to VendorProfile model
3. Run migrations: `python manage.py makemigrations && python manage.py migrate`

### Change Approval Logic
Edit `accounts/views.py` in the `vendor_login()` function

### Add Email Notifications
Install `django-celery` and modify views to send emails on approval

## 📚 Technologies Used

- **Backend**: Django 5.2.8
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, Bootstrap 5
- **Authentication**: Django's built-in authentication system
- **Icons**: Font Awesome 6.4.0
- **Python Version**: 3.8+

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Run on different port
python manage.py runserver 8001
```

### Database Issues
```bash
# Reset database (WARNING: deletes all data)
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

### Static Files Not Loading
```bash
python manage.py collectstatic --noinput
```

### Template Not Found
Ensure `TEMPLATES['DIRS']` in settings.py points to the templates folder

## 📝 Notes

- **Development Only**: Current setup is for development. Use proper WSGI server for production
- **Email Backend**: Currently uses console backend. Configure SMTP for production
- **Secret Key**: Change SECRET_KEY in settings.py for production
- **Debug Mode**: Set DEBUG = False in production

## 🔮 Future Enhancements

- [ ] Email verification for accounts
- [ ] OAuth2 social login integration
- [ ] Two-factor authentication (2FA)
- [ ] Email notifications on vendor approval
- [ ] Customer review and rating system
- [ ] Product management for vendors
- [ ] Order management system
- [ ] Payment gateway integration
- [ ] Admin analytics dashboard
- [ ] API endpoints for mobile app

## 📞 Support

For issues or questions, contact the development team or check Django documentation at https://docs.djangoproject.com/

## 📄 License

This project is part of the internship program. All rights reserved.

---

**Created**: November 11, 2025  
**Django Version**: 5.2.8  
**Python Version**: 3.8+
