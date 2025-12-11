```mermaid
flowchart TD
    Start([🎓 Student Starts Assignment]) --> LoadContext[📖 Load Assignment Context]
    LoadContext --> InitializeChat[💬 Initialize Chat Interface]
    InitializeChat --> WaitInput[⏳ Wait for Student Input]
    
    WaitInput --> StudentInput[✏️ Student Types Response]
    StudentInput --> ValidateInput{🔍 Input Valid?}
    ValidateInput -->|❌ Empty| WaitInput
    ValidateInput -->|✅ Valid| ProcessInput[⚙️ Process Input]
    
    ProcessInput --> BuildSocraticPrompt[📝 Build Socratic Prompt]
    BuildSocraticPrompt --> AddContext[📚 Add Assignment Context]
    AddContext --> AddPrinciples[🧠 Add Socratic Principles]
    AddPrinciples --> AddStrategies[🎯 Add Teaching Strategies]
    AddStrategies --> SendToGemini[🚀 Send to Gemini AI]
    
    SendToGemini --> GeminiProcessing[🧠 Gemini AI Processing]
    GeminiProcessing --> GeminiSuccess{✅ AI Response Success?}
    
    GeminiSuccess -->|❌ Error| HandleAIError[🚨 Handle AI Error]
    HandleAIError --> FallbackResponse[🔄 Generate Fallback Response]
    FallbackResponse --> DisplayFallback[📱 Display Error Message]
    DisplayFallback --> WaitInput
    
    GeminiSuccess -->|✅ Success| ParseResponse[📊 Parse AI Response]
    ParseResponse --> ExtractParts[🔄 Extract UMPAN_BALIK & VISUALISASI]
    ExtractParts --> ValidateFormat{🔍 Valid Format?}
    
    ValidateFormat -->|❌ Invalid| UseFullResponse[📝 Use Full Response as Feedback]
    ValidateFormat -->|✅ Valid| SeparateParts[✂️ Separate Feedback & Visualization]
    
    UseFullResponse --> FormatFeedback[🎨 Format Markdown to HTML]
    SeparateParts --> FormatFeedback
    
    FormatFeedback --> ApplyStyles[🎨 Apply CSS Classes]
    ApplyStyles --> CheckVisualization{🖼️ Visualization Needed?}
    
    CheckVisualization -->|❌ No| CreatePlaceholder[📝 Create Text Placeholder]
    CreatePlaceholder --> PrepareResponse[📦 Prepare JSON Response]
    
    CheckVisualization -->|✅ Yes| ValidatePrompt{🔍 Valid Viz Prompt?}
    ValidatePrompt -->|❌ Invalid| CreatePlaceholder
    ValidatePrompt -->|✅ Valid| CallHuggingFace[🎨 Call Hugging Face API]
    
    CallHuggingFace --> HFProcessing[🖼️ Generate Image with Qwen/Qwen-Image]
    HFProcessing --> HFSuccess{✅ Image Generation Success?}
    
    HFSuccess -->|❌ Error| HandleHFError[🚨 Handle HF Error]
    HandleHFError --> CreateTextFallback[📝 Create Text Description Fallback]
    CreateTextFallback --> PrepareResponse
    
    HFSuccess -->|✅ Success| ConvertImage[🔄 Convert PIL to Base64]
    ConvertImage --> CreateImageHTML[🖼️ Create Image HTML with Styling]
    CreateImageHTML --> PrepareResponse
    
    PrepareResponse --> SendResponse[📤 Send JSON Response to Frontend]
    SendResponse --> UpdateUI[🖥️ Update Chat Interface]
    UpdateUI --> DisplayMessage[💬 Display AI Message]
    DisplayMessage --> DisplayVisualization[🎨 Display Visualization]
    DisplayVisualization --> ScrollToBottom[⬇️ Scroll Chat to Bottom]
    
    ScrollToBottom --> ContinueChat{🔄 Continue Conversation?}
    ContinueChat -->|✅ Yes| WaitInput
    ContinueChat -->|❌ No| SaveProgress[💾 Save Learning Progress]
    SaveProgress --> UpdateDatabase[🗄️ Update Progress in Database]
    UpdateDatabase --> EndSession([🏁 End Learning Session])
    
    %% === PARALLEL PROCESSES ===
    subgraph AIProcessing [🤖 AI Processing Pipeline]
        direction TB
        A1[🧠 Socratic Method Analysis] --> A2[🎯 Generate Guiding Questions]
        A2 --> A3[💡 Provide Conceptual Hints]
        A3 --> A4[🎨 Suggest Visualization]
    end
    
    subgraph ErrorRecovery [🚨 Error Recovery System]
        direction TB
        E1[🔍 Detect Error Type] --> E2[📝 Log Error Details]
        E2 --> E3[🔄 Generate Appropriate Fallback]
        E3 --> E4[📱 Maintain User Experience]
    end
    
    subgraph QualityControl [✅ Quality Assurance]
        direction TB
        Q1[🔍 Validate Response Content] --> Q2[🎨 Check Formatting]
        Q2 --> Q3[🖼️ Verify Image Quality]
        Q3 --> Q4[📊 Ensure Educational Value]
    end
    
    %% === MATH BUDDY FLOW ===
    subgraph MathBuddy [🤖 AI Math Buddy (Free Mode)]
        direction TD
        MB1([🎓 Student Opens Math Buddy]) --> MB2[❓ Ask Any Math Question]
        MB2 --> MB3[🧠 Process with Enhanced Prompt]
        MB3 --> MB4[💭 Generate Comprehensive Explanation]
        MB4 --> MB5{🎨 Visualization Helpful?}
        MB5 -->|Yes| MB6[🖼️ Generate Supporting Image]
        MB5 -->|No| MB7[📱 Show Text Response]
        MB6 --> MB7
        MB7 --> MB8{💬 Ask Another Question?}
        MB8 -->|Yes| MB2
        MB8 -->|No| MB9([🏁 End Free Tutoring])
    end
    
    %% === STYLING ===
    classDef startEnd fill:#e1f5fe,stroke:#01579b,stroke-width:3px,color:#000
    classDef process fill:#f3e5f5,stroke:#4a148c,stroke-width:2px,color:#000
    classDef decision fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#000
    classDef error fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#000
    classDef ai fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px,color:#000
    classDef data fill:#f1f8e9,stroke:#33691e,stroke-width:2px,color:#000
    classDef ui fill:#fce4ec,stroke:#880e4f,stroke-width:2px,color:#000
    
    class Start,EndSession startEnd
    class LoadContext,ProcessInput,BuildSocraticPrompt,FormatFeedback process
    class ValidateInput,GeminiSuccess,ValidateFormat,CheckVisualization decision
    class HandleAIError,HandleHFError,CreateTextFallback error
    class GeminiProcessing,CallHuggingFace,HFProcessing ai
    class SaveProgress,UpdateDatabase data
    class UpdateUI,DisplayMessage,DisplayVisualization ui
```