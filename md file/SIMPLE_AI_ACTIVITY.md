```mermaid
flowchart TD
    Start([Student Opens Assignment]) --> LoadQuestions[Load Questions]
    LoadQuestions --> ShowQuestion[Show Current Question]
    ShowQuestion --> WaitAnswer[Wait for Student Answer]
    
    WaitAnswer --> StudentTypes[Student Types Answer]
    StudentTypes --> SendToAI[Send to AI Tutor]
    SendToAI --> AIThinks[AI Processes with Socratic Method]
    
    AIThinks --> AIResponds[AI Generates Response]
    AIResponds --> NeedImage{Need Visualization?}
    
    NeedImage -->|Yes| GenerateImage[Generate Math Image]
    NeedImage -->|No| ShowFeedback[Show AI Feedback]
    GenerateImage --> ShowFeedback
    
    ShowFeedback --> MoreQuestions{More Questions?}
    MoreQuestions -->|Yes| ShowQuestion
    MoreQuestions -->|No| Complete[Assignment Complete]
    
    Complete --> Dashboard[Back to Dashboard]
    
    %% Math Buddy Flow
    MathBuddy([AI Math Buddy]) --> AskAnything[Ask Any Math Question]
    AskAnything --> AIHelps[AI Helps with Explanation]
    AIHelps --> Satisfied{Question Answered?}
    Satisfied -->|No| AskAnything
    Satisfied -->|Yes| MathBuddy
    
    %% Styling
    classDef start fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    classDef decision fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef ai fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    classDef end fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    
    class Start,MathBuddy start
    class NeedImage,MoreQuestions,Satisfied decision
    class AIThinks,AIResponds,AIHelps,GenerateImage ai
    class Complete,Dashboard end
```