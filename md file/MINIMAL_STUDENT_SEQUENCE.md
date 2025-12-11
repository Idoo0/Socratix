```mermaid
sequenceDiagram
    participant S as 👨‍🎓 Student
    participant App as 📱 Socratix
    participant DB as 💾 Database

    Note over S, DB: Student Learning Journey

    S->>App: Login as Student
    App->>DB: Verify credentials
    DB-->>App: Student authenticated
    App-->>S: Welcome to your dashboard

    S->>App: Join class with code "ABC123"
    App->>DB: Add student to class
    DB-->>App: Enrollment successful
    App-->>S: You joined "Math 101"!

    S->>App: View my classes
    App->>DB: Get enrolled classes
    DB-->>App: List of classes
    App-->>S: Show "Math 101" and assignments

    S->>App: Open "Algebra Basics" assignment
    App->>DB: Load assignment questions
    DB-->>App: Questions ready
    App-->>S: Show first math problem

    S->>App: Submit answer "x = 5"
    App->>DB: Save progress
    DB-->>App: Progress saved
    App-->>S: Answer recorded, AI will help next

    S->>App: Browse all available classes
    App->>DB: Get all classes
    DB-->>App: Complete class list
    App-->>S: Show classes you can join

    S->>App: Logout
    App-->>S: See you next time!
```