```mermaid
flowchart LR
    %% Actors
    Guru([👨‍🏫 Guru])
    Siswa([👨‍🎓 Siswa])
    AI([🤖 AI System])
    
    %% System Boundary
    subgraph Socratix["🎓 Socratix Learning Platform"]
        direction TB
        
        %% Authentication Use Cases
        subgraph Auth["🔐 Authentication"]
            Login[Login to System]
            Logout[Logout from System]
        end
        
        %% Guru Use Cases
        subgraph GuruUC["👨‍🏫 Guru Functions"]
            CreateClass[Create Class]
            ManageClass[Manage Class]
            CreateStudent[Create Student Account]
            CreateAssignment[Create Assignment]
            ViewProgress[View Student Progress]
        end
        
        %% Student Use Cases
        subgraph SiswaUC["👨‍🎓 Student Functions"]
            JoinClass[Join Class]
            ViewClasses[View All Classes]
            DoAssignment[Do Assignment]
            ChatWithAI[Chat with AI Tutor]
            FreeMathHelp[Use AI Math Buddy]
        end
        
        %% AI Use Cases
        subgraph AIUC["🤖 AI Functions"]
            SocraticTutoring[Provide Socratic Tutoring]
            GenerateViz[Generate Visualizations]
            AnswerQuestions[Answer Math Questions]
        end
    end
    
    %% Relationships
    Guru -.-> Login
    Guru -.-> Logout
    Guru -.-> CreateClass
    Guru -.-> ManageClass
    Guru -.-> CreateStudent
    Guru -.-> CreateAssignment
    Guru -.-> ViewProgress
    
    Siswa -.-> Login
    Siswa -.-> Logout
    Siswa -.-> JoinClass
    Siswa -.-> ViewClasses
    Siswa -.-> DoAssignment
    Siswa -.-> ChatWithAI
    Siswa -.-> FreeMathHelp
    
    AI -.-> SocraticTutoring
    AI -.-> GenerateViz
    AI -.-> AnswerQuestions
    
    %% Dependencies
    DoAssignment --> SocraticTutoring
    ChatWithAI --> SocraticTutoring
    FreeMathHelp --> AnswerQuestions
    SocraticTutoring --> GenerateViz
    AnswerQuestions --> GenerateViz
    
    %% Styling
    classDef actor fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    classDef usecase fill:#f3e5f5,stroke:#7b1fa2,stroke-width:1px
    classDef system fill:#fff,stroke:#666,stroke-width:2px
    classDef ai fill:#e8f5e8,stroke:#388e3c,stroke-width:1px
    
    class Guru,Siswa,AI actor
    class Socratix system
    class SocraticTutoring,GenerateViz,AnswerQuestions ai
```