# ScholarshipFinder

A full-stack application designed to help students find and track scholarships that match their profile, with AI-powered eligibility matching and deadline management.

## 🎯 Project Overview

ScholarshipFinder is a comprehensive scholarship discovery and application tracking platform that:
- Matches students with relevant scholarships based on their profile
- Provides AI-assisted cover letter and personal statement generation
- Tracks application deadlines and progress
- Manages eligibility requirements and matching scores
- Offers an admin dashboard for scholarship management

## 📁 Project Structure

```
ScholarshipFinder/
├── backend/                 # Python FastAPI backend
│   ├── models/             # Database models
│   ├── routers/            # API endpoints
│   ├── schemas/            # Pydantic schemas
│   ├── services/           # Business logic services
│   ├── middleware/         # Authentication & authorization
│   ├── main.py             # FastAPI app initialization
│   ├── database.py         # Database configuration
│   └── requirements.txt    # Python dependencies
└── frontend/               # Next.js React frontend
    ├── app/                # Next.js pages and layouts
    ├── components/         # Reusable React components
    ├── hooks/              # Custom React hooks
    ├── lib/                # Utilities and API client
    ├── public/             # Static assets
    └── package.json        # Node.js dependencies
```

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL
- **Authentication**: JWT
- **AI Services**: Groq (LLM), Tavily (Search)
- **ORM**: SQLAlchemy

### Frontend
- **Framework**: Next.js (React)
- **Language**: TypeScript
- **Styling**: CSS
- **HTTP Client**: Axios
- **Authentication**: JWT with useAuth hook

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 16+
- PostgreSQL
- Git

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   - Create a `.env` file with database credentials and API keys
   - Configure database connection string
   - Add Groq and Tavily API keys

5. Initialize the database:
   ```bash
   python database.py
   ```

6. Seed sample data (optional):
   ```bash
   python seed_scholarships.py
   ```

7. Run the backend server:
   ```bash
   python main.py
   ```
   Backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Set up environment variables:
   - Create a `.env.local` file with API endpoint configuration
   - Set `NEXT_PUBLIC_API_URL` to your backend URL

4. Run the development server:
   ```bash
   npm run dev
   ```
   Frontend will be available at `http://localhost:3000`

## 📚 Key Features

### Student Dashboard
- **Scholarship Matching**: AI-powered recommendations based on profile
- **Profile Management**: Complete student information and eligibility criteria
- **Application Tracking**: Monitor submission status and deadlines
- **Saved Scholarships**: Bookmark and organize interesting opportunities
- **Deadline Calendar**: View upcoming application deadlines
- **Cover Letters**: AI-assisted cover letter generation
- **Personal Statements**: AI-assisted personal statement generation

### Admin Dashboard
- **Scholarship Management**: Add, edit, and manage scholarship listings
- **User Management**: View and manage student accounts
- **Eligibility Criteria**: Configure matching algorithms

## 🔐 Authentication

- User registration and login
- Role-based access control (student, admin)
- JWT token-based authentication
- Protected API endpoints with middleware guards

## 📊 Core Models

- **User**: Student and admin accounts
- **StudentProfile**: Student eligibility information
- **Scholarship**: Scholarship listings and details
- **Match**: Scholarship-student matching scores
- **ApplicationTracker**: Application status and progress
- **CoverLetter**: Generated cover letters for applications
- **PersonalStatement**: Generated personal statements

## 🔌 API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - User login
- `POST /auth/logout` - User logout

### Profile
- `GET /profile` - Get user profile
- `PUT /profile` - Update user profile

### Scholarships
- `GET /scholarships` - List all scholarships
- `GET /scholarships/{id}` - Get scholarship details
- `POST /scholarships` - Create new scholarship (admin)

### Matches
- `GET /matches` - Get matched scholarships for user
- `GET /matches/{id}` - Get match details

### Application Tracking
- `GET /tracker` - Get application status
- `POST /tracker` - Create new application entry
- `PUT /tracker/{id}` - Update application status

### Cover Letters & Statements
- `POST /cover-letters` - Generate cover letter
- `POST /statements` - Generate personal statement

## 🎓 Services

### AuthService
Handles user authentication, JWT token generation, and password management

### MatchingService
Implements the scholarship matching algorithm based on eligibility criteria

### GroqService
Integrates with Groq LLM for AI-assisted content generation

### TavilyService
Integrates with Tavily API for scholarship search and research

### DeadlineService
Manages scholarship deadlines and notifications

## 📝 Environment Variables

Create `.env` files in both backend and frontend directories:

**Backend (.env)**
```
DATABASE_URL=postgresql://user:password@localhost:5432/scholarshipfinder
SECRET_KEY=your-secret-key
GROQ_API_KEY=your-groq-api-key
TAVILY_API_KEY=your-tavily-api-key
```

**Frontend (.env.local)**
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🧪 Development

### Running Tests
```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

### Code Quality
```bash
# Backend linting
cd backend
pylint models/ routers/ services/

# Frontend linting
cd frontend
npm run lint
```

## 📖 Documentation

- [Backend Code Explainer](./code_explainer.md)
- [Frontend Architecture](./frontend/README.md)
- [Copilot Prompt Guide](./ScholarshipFinder_Copilot_Prompt.md)

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## 📄 License

This project is provided as-is for educational purposes.

## 📧 Support

For questions or issues, please refer to the project documentation or create an issue in the repository.
