```mermaid
sequenceDiagram
    participant User as 👤 User
    participant App as 🌐 Socratix App
    participant DB as 💾 Database
    participant AI as 🤖 AI Services

    Note over User, AI: Simple Socratix Learning Flow

    %% Login
    User->>App: Login (Guru/Student)
    App->>DB: Check credentials
    DB-->>App: User verified
    App-->>User: Show dashboard

    %% Guru creates class
    Note over User, DB: Guru Flow
    User->>App: Create new class
    App->>DB: Save class
    DB-->>App: Class created
    App-->>User: Class ready

    User->>App: Create assignment
    App->>DB: Save assignment
    DB-->>App: Assignment saved
    App-->>User: Assignment created

    %% Student joins and works
    Note over User, AI: Student Learning Flow
    User->>App: Join class with code
    App->>DB: Add student to class
    DB-->>App: Student enrolled
    App-->>User: Welcome to class

    User->>App: Open assignment
    App->>DB: Get questions
    DB-->>App: Questions loaded
    App-->>User: Show assignment

    %% AI Tutoring
    Note over User, AI: AI Tutoring Process
    User->>App: Submit answer
    App->>AI: Send for Socratic response
    AI-->>App: AI feedback + visualization
    App-->>User: Show AI guidance

    User->>App: Continue conversation
    App->>AI: Process follow-up
    AI-->>App: More guidance
    App-->>User: Keep learning

    %% Math Buddy
    Note over User, AI: Free AI Chat
    User->>App: Open Math Buddy
    App-->>User: Free chat ready

    User->>App: Ask math question
    App->>AI: Process question
    AI-->>App: Explanation + image
    App-->>User: Show answer

    User->>App: Logout
    App-->>User: Goodbye!
```