```mermaid
flowchart TD
    Start([User Opens Socratix]) --> RoleSelect{Choose Role}
    
    %% GURU PATH
    RoleSelect -->|Guru| GuruLogin[Login as Guru]
    GuruLogin --> GuruAuth{Valid Login?}
    GuruAuth -->|No| GuruLogin
    GuruAuth -->|Yes| GuruDashboard[Guru Dashboard]
    
    GuruDashboard --> GuruAction{What to do?}
    GuruAction -->|Create Class| NewClass[Create New Class]
    GuruAction -->|Create Student| NewStudent[Create Student Account]
    GuruAction -->|Manage Class| ViewClass[View Class Details]
    GuruAction -->|Logout| Logout[Logout]
    
    NewClass --> GuruDashboard
    NewStudent --> GuruDashboard
    ViewClass --> CreateAssignment[Create Assignment]
    CreateAssignment --> GuruDashboard
    
    %% STUDENT PATH
    RoleSelect -->|Student| StudentLogin[Login as Student]
    StudentLogin --> StudentAuth{Valid Login?}
    StudentAuth -->|No| StudentLogin
    StudentAuth -->|Yes| StudentDashboard[Student Dashboard]
    
    StudentDashboard --> StudentAction{What to do?}
    StudentAction -->|View Classes| AllClasses[Browse All Classes]
    StudentAction -->|Join Class| JoinClass[Enter Class Code]
    StudentAction -->|Do Assignment| WorkAssignment[Work on Assignment]
    StudentAction -->|Free AI Chat| MathBuddy[AI Math Buddy]
    StudentAction -->|Logout| Logout
    
    AllClasses --> StudentDashboard
    JoinClass --> StudentDashboard
    MathBuddy --> ChatWithAI[Chat with AI]
    ChatWithAI --> MathBuddy
    
    %% ASSIGNMENT WORKFLOW
    WorkAssignment --> LoadQuestions[Load Assignment Questions]
    LoadQuestions --> StudentAnswer[Student Answers Question]
    StudentAnswer --> AIResponse[AI Gives Socratic Response]
    AIResponse --> GenerateViz{Need Visualization?}
    GenerateViz -->|Yes| CreateImage[Generate Math Image]
    GenerateViz -->|No| ShowResponse[Show AI Response]
    CreateImage --> ShowResponse
    ShowResponse --> MoreQuestions{More Questions?}
    MoreQuestions -->|Yes| StudentAnswer
    MoreQuestions -->|No| StudentDashboard
    
    Logout --> Start
    
    %% STYLING
    classDef start fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    classDef decision fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef process fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef ai fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    
    class Start,Logout start
    class RoleSelect,GuruAuth,StudentAuth,GuruAction,StudentAction,GenerateViz,MoreQuestions decision
    class GuruLogin,StudentLogin,GuruDashboard,StudentDashboard,NewClass,NewStudent process
    class AIResponse,ChatWithAI,CreateImage ai
```