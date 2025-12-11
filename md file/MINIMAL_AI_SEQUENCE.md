```mermaid
sequenceDiagram
    participant S as 👨‍🎓 Student
    participant App as 📱 Socratix
    participant AI as 🧠 AI Tutor

    Note over S, AI: Simple AI Learning Session

    S->>App: "I need help with 2x + 3 = 11"
    App->>AI: Process with Socratic method
    AI-->>App: "Great start! What does the 3 represent?"
    App-->>S: Show AI response

    S->>App: "The 3 is added to 2x"
    App->>AI: Analyze student understanding
    AI-->>App: "Exactly! How can we isolate 2x?"
    App-->>S: AI guides with questions

    S->>App: "Subtract 3 from both sides?"
    App->>AI: Check reasoning
    AI-->>App: "Perfect! Show me the result" + [Image of equation]
    App-->>S: AI feedback + math visualization

    S->>App: "So 2x = 8, then x = 4"
    App->>AI: Verify solution
    AI-->>App: "Excellent work! 🎉"
    App-->>S: Celebration + next challenge
```