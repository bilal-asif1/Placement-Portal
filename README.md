# Placement Portal

A comprehensive placement management system built with Next.js + TypeScript frontend and Flask + SQLite backend.

## 🚀 Features

### **Role-Based Access Control**
- **Admin Dashboard**: Manage students, companies, drives, and applications
- **Student Dashboard**: View approved drives, apply to placements, track applications
- **Company Dashboard**: Create drives, manage applications, view company profile

### **Core Functionality**
- ✅ User authentication (login, registration)
- ✅ Role-based dashboards with live data
- ✅ Placement drive management
- ✅ Application tracking and status updates
- ✅ Company approval workflow
- ✅ Input validation and error handling
- ✅ Responsive design with Tailwind CSS

## 🛠 Tech Stack

### **Frontend**
- **Framework**: Next.js 16 with TypeScript
- **Styling**: Tailwind CSS
- **UI Components**: Custom components with NextAdmin template
- **State Management**: React hooks
- **API Client**: Axios-based client with error handling

### **Backend**
- **Framework**: Flask (Python)
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Session-based with mock JWT tokens
- **API**: RESTful endpoints with proper validation

## 📁 Project Structure

```
placementportall/
├── backend/                 # Flask backend
│   ├── app.py            # Main Flask application
│   ├── models.py          # SQLAlchemy models
│   └── database.db        # SQLite database
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/          # Next.js App Router pages
│   │   ├── components/    # Reusable UI components
│   │   ├── lib/          # Utilities and API client
│   │   └── ...
│   └── ...
└── README.md              # This file
```

## 🚀 Quick Start

### **Prerequisites**
- Node.js 18+ and npm
- Python 3.8+ and pip
- Git

### **Installation**

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd placementportall
   ```

2. **Install Backend Dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. **Install Frontend Dependencies**
   ```bash
   cd frontend
   npm install
   ```

### **Running the Application**

1. **Start the Flask Backend**
   ```bash
   cd backend
   python app.py
   ```
   The backend will start on `http://127.0.0.1:5000`

2. **Start the Next.js Frontend**
   ```bash
   cd frontend
   npm run dev
   ```
   The frontend will start on `http://localhost:3000`

3. **Access the Application**
   Open your browser and navigate to `http://localhost:3000`

## 🔐 Default Credentials

### **Admin Account**
- **Email**: `admin@placement.com`
- **Password**: `admin123`
- **Role**: `Admin`

### **Student Registration**
- Click "Register as Student" on the login page
- Fill in personal details, department, graduation year
- Automatic login after registration

### **Company Registration**
- Click "Register as Company" on the login page
- Fill in company details, HR contact information
- Requires admin approval before creating drives

## 📊 API Endpoints

### **Authentication**
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout

### **Students**
- `POST /api/register/student` - Student registration
- `GET /api/student/profile` - Get student profile
- `GET /api/student/applications` - Get student applications
- `POST /api/student/apply` - Apply to drive

### **Companies**
- `POST /api/register/company` - Company registration
- `GET /api/company/profile` - Get company profile
- `GET /api/company/drives` - Get company drives
- `GET /api/company/applications` - Get company applications

### **Drives**
- `GET /api/drives` - Get all drives (filter by status)
- `POST /api/drives` - Create new drive
- `PUT /api/company/drives/{id}/close` - Close drive

### **Applications**
- `GET /api/applications` - Get all applications
- `PUT /api/applications/{id}/status` - Update application status

### **Admin**
- `GET /api/admin/stats` - Get dashboard statistics
- `GET /api/students` - Get all students
- `GET /api/companies` - Get all companies

## 🎨 UI Components

### **Enhanced Components**
- **Badge**: Color-coded status badges with hover effects
- **Modal**: Confirmation dialogs for destructive actions
- **Notification**: Success/error messages with auto-dismiss
- **Card**: Consistent card layouts with shadows

### **Status Colors**
- **Applied**: Blue (`bg-blue-100 text-blue-800`)
- **Shortlisted**: Yellow (`bg-yellow-100 text-yellow-800`)
- **Selected**: Green (`bg-green-100 text-green-800`)
- **Rejected**: Red (`bg-red-100 text-red-800`)
- **Pending**: Gray (`bg-gray-100 text-gray-800`)

## 📱 Responsive Design

The application is fully responsive and works on:
- **Desktop**: Full-featured experience with all components
- **Tablet**: Optimized layout with touch-friendly controls
- **Mobile**: Simplified navigation and stacked layouts

## ✨ Key Features

### **Validation**
- **Frontend**: Client-side validation with real-time error messages
- **Backend**: Input validation with proper error responses
- **Forms**: Email format, password strength, required fields

### **User Experience**
- **Loading states**: Visual feedback during API calls
- **Error handling**: User-friendly error messages
- **Success notifications**: Confirmation messages for actions
- **Hover effects**: Interactive feedback on buttons and links

### **Security**
- **Input validation**: Prevents malicious input
- **SQL injection protection**: SQLAlchemy ORM
- **Password hashing**: Secure password storage
- **Role-based access**: Proper authorization checks

## 🧪 Database Schema

### **Users Table**
- `id` (Primary Key)
- `email` (Unique)
- `password_hash` (Hashed)
- `role` (admin/student/company)
- `is_active` (Boolean)
- `created_at` (Timestamp)

### **Students Table**
- `id` (Primary Key)
- `user_id` (Foreign Key)
- `name`, `department`, `graduation_year`
- `roll_number` (Unique)
- `phone`, `address`
- `resume_path` (File path)

### **Companies Table**
- `id` (Primary Key)
- `user_id` (Foreign Key)
- `company_name`, `hr_contact`, `hr_email`
- `website`, `phone`, `address`, `description`
- `approval_status` (pending/approved/rejected)

### **Drives Table**
- `id` (Primary Key)
- `company_id` (Foreign Key)
- `job_title`, `job_description`, `eligibility`
- `deadline`, `status` (pending/approved/closed)
- `created_at` (Timestamp)

### **Applications Table**
- `id` (Primary Key)
- `student_id`, `drive_id` (Foreign Keys)
- `status` (applied/shortlisted/selected/rejected)
- `applied_on` (Timestamp)
- **Unique Constraint**: (student_id, drive_id)

## 🔧 Development

### **Environment Variables**
Create a `.env` file in the root directory:
```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:5000
```

### **Available Scripts**
```bash
# Frontend
npm run dev          # Start development server
npm run build        # Build for production
npm run start        # Start production server

# Backend
python app.py         # Start Flask development server
```

## 📝 Testing

### **Manual Testing**
1. **Authentication**: Test login, registration, role-based access
2. **CRUD Operations**: Create, read, update, delete operations
3. **Validation**: Test form validation with invalid inputs
4. **Error Handling**: Verify proper error messages and status codes

### **Test Cases**
- ✅ User registration with valid/invalid data
- ✅ User login with correct/incorrect credentials
- ✅ Role-based dashboard access
- ✅ Drive creation and application submission
- ✅ Application status updates
- ✅ Company approval workflow

## 🚀 Deployment

### **Production Build**
```bash
# Frontend
cd frontend
npm run build

# Backend (Production ready)
cd backend
# Use production WSGI server like Gunicorn
pip install gunicorn
gunicorn app:app
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 📞 Support

For support and questions, please create an issue in the repository or contact the development team.

---

**Placement Portal** - Connecting talent with opportunities through technology. 🎓💼
# placementportal
