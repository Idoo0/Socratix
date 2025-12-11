```mermaid
sequenceDiagram
    participant T as 👨‍🏫 Teacher
    participant S as 👨‍🎓 Student
    participant App as 📱 Socratix
    participant DB as 💾 Database

    Note over T, DB: Teacher vs Student - Complete Flow

    %% Login Phase
    rect rgb(240, 248, 255)
        Note over T, S: Both Login to System
        T->>App: Login as Teacher
        S->>App: Login as Student
        App->>DB: Verify both credentials
        DB-->>App: Both authenticated
        App-->>T: Teacher dashboard
        App-->>S: Student dashboard
    end

    %% Teacher Setup Phase
    rect rgb(255, 248, 240)
        Note over T, DB: Teacher Prepares Learning
        T->>App: Create class "Math 101"
        App->>DB: Save class + generate code
        DB-->>App: Class ready with code ABC123
        App-->>T: Share code ABC123 with students
        
        T->>App: Create assignment "Algebra"
        App->>DB: Save assignment + questions
        DB-->>App: Assignment ready
        App-->>T: Students can now access it
    end

    %% Student Learning Phase
    rect rgb(248, 255, 248)
        Note over S, DB: Student Joins & Learns
        S->>App: Join class with "ABC123"
        App->>DB: Enroll student in class
        DB-->>App: Enrollment successful
        App-->>S: Welcome to Math 101!
        
        S->>App: View assignments
        App->>DB: Get available assignments
        DB-->>App: Assignment list
        App-->>S: Show "Algebra" assignment
        
        S->>App: Start working on assignment
        App->>DB: Track progress
        DB-->>App: Progress saved
        App-->>S: Ready for AI tutoring
    end

    %% Monitoring Phase
    rect rgb(255, 240, 255)
        Note over T, S: Teacher Monitors Progress
        T->>App: Check student progress
        App->>DB: Get class statistics
        DB-->>App: Student performance data
        App-->>T: Show how students are doing
    end
```