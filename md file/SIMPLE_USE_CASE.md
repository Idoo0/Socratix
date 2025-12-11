```mermaid
graph LR
    %% Actors
    G[👨‍🏫 Guru]
    S[👨‍🎓 Student]
    AI[🤖 AI Tutor]
    
    %% Use Cases
    subgraph System["🎓 Socratix Platform"]
        UC1((Login))
        UC2((Create Class))
        UC3((Create Assignment))
        UC4((Manage Students))
        UC5((Join Class))
        UC6((Do Assignment))
        UC7((Get AI Help))
        UC8((Math Buddy Chat))
        UC9((Generate Images))
        UC10((Socratic Teaching))
    end
    
    %% Guru connections
    G --- UC1
    G --- UC2
    G --- UC3
    G --- UC4
    
    %% Student connections
    S --- UC1
    S --- UC5
    S --- UC6
    S --- UC7
    S --- UC8
    
    %% AI connections
    AI --- UC9
    AI --- UC10
    
    %% Use case relationships
    UC6 -.-> UC10
    UC7 -.-> UC10
    UC8 -.-> UC10
    UC10 -.-> UC9
    
    %% Styling
    classDef actor fill:#e3f2fd,stroke:#1976d2,stroke-width:3px
    classDef usecase fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef ai fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    
    class G,S,AI actor
    class UC1,UC2,UC3,UC4,UC5,UC6,UC7,UC8 usecase
    class UC9,UC10 ai
```