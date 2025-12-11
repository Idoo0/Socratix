```mermaid
sequenceDiagram
    participant T as 👨‍🏫 Teacher
    participant App as 📱 Socratix
    participant DB as 💾 Database

    Note over T, DB: Teacher Workflow

    T->>App: Login as Teacher
    App->>DB: Verify credentials
    DB-->>App: Teacher authenticated
    App-->>T: Welcome to dashboard

    T->>App: Create new class "Math 101"
    App->>DB: Save class with code ABC123
    DB-->>App: Class created
    App-->>T: Class ready! Share code: ABC123

    T->>App: Create student account "John Doe"
    App->>DB: Save student credentials
    DB-->>App: Student account created
    App-->>T: Student can now login

    T->>App: Create assignment "Algebra Basics"
    App->>DB: Save assignment + questions
    DB-->>App: Assignment ready
    App-->>T: Students can now work on it

    T->>App: View class progress
    App->>DB: Get student statistics
    DB-->>App: Progress data
    App-->>T: Show student performance

    T->>App: Logout
    App-->>T: Goodbye!
```