```mermaid
sequenceDiagram
    participant S as 👨‍🎓 Student
    participant UI as 💻 Frontend (HTML/JS)
    participant Flask as 🌐 Flask Server
    participant Gemini as 🧠 Gemini AI
    participant HF as 🎨 Hugging Face
    participant DB as 💾 Database

    Note over S, DB: Detailed AI Tutoring Flow - Socratic Method Implementation

    %% === INITIAL SETUP ===
    rect rgb(240, 248, 255)
        Note over S, DB: Session Initialization
        S->>UI: Click on assignment
        UI->>Flask: GET /siswa/kerjakan-tugas/{id_tugas}
        Flask->>DB: SELECT tugas, soal WHERE id_tugas=?
        DB-->>Flask: Assignment data & questions
        Flask->>UI: Render chat interface
        UI->>S: Display assignment with AI chat
    end

    %% === SOCRATIC CONVERSATION CYCLE ===
    rect rgb(255, 248, 240)
        Note over S, HF: Interactive Learning Loop
        
        loop Every Student Message
            S->>UI: Type mathematical question/answer
            UI->>UI: appendMessage(message, 'user')
            UI->>Flask: POST /api/socrates-chat
            Note over UI, Flask: {pertanyaan_soal, jawaban_siswa, id_soal}

            %% === AI PROCESSING ===
            rect rgb(255, 255, 240)
                Note over Flask, Gemini: Enhanced Socratic Method Processing
                Flask->>Flask: Build comprehensive prompt
                Note over Flask: Includes:<br/>- Socratic principles<br/>- Context analysis<br/>- Engagement strategies<br/>- Visualization triggers
                
                Flask->>Gemini: model.generate_content(enhanced_prompt)
                Note over Gemini: Process with:<br/>- Student response analysis<br/>- Socratic questioning strategy<br/>- Conceptual exploration<br/>- Visualization description
                Gemini-->>Flask: Structured response (UMPAN_BALIK + VISUALISASI)
            end

            %% === RESPONSE PARSING ===
            Flask->>Flask: Parse AI response
            alt Valid Format (UMPAN_BALIK: ... VISUALISASI: ...)
                Flask->>Flask: Extract feedback & visualization prompt
            else Invalid Format
                Flask->>Flask: Use entire response as feedback
            end

            %% === MARKDOWN FORMATTING ===
            Flask->>Flask: format_markdown_to_html(feedback)
            Note over Flask: Convert:<br/>**bold** → <strong class="..."><br/>*italic* → <em class="..."><br/>Lists, headings, code blocks

            %% === VISUALIZATION GENERATION ===
            alt Visualization Prompt Available
                rect rgb(240, 255, 240)
                    Note over Flask, HF: Image Generation Process
                    Flask->>Flask: generate_visualization_image(prompt)
                    Flask->>HF: text_to_image(prompt, model="Qwen/Qwen-Image")
                    Note over HF: Generate mathematical<br/>visualization based on<br/>AI description
                    HF-->>Flask: PIL Image object
                    Flask->>Flask: Convert PIL → base64
                    Flask->>Flask: Create image HTML with styling
                end
            else No Visualization
                Flask->>Flask: Create "focus on concepts" placeholder
            end

            %% === RESPONSE DELIVERY ===
            Flask->>UI: JSON response
            Note over Flask, UI: {<br/>"umpan_balik": formatted_html,<br/>"visualisasi": image_or_placeholder_html<br/>}
            
            UI->>UI: appendMessage(data.umpan_balik, 'ai')
            UI->>UI: Update visualization area
            UI->>S: Display formatted AI response with image
        end
    end

    %% === FREE MATH BUDDY FLOW ===
    rect rgb(248, 255, 248)
        Note over S, HF: AI Math Buddy (Free Tutoring)
        S->>UI: Navigate to AI Math Buddy
        UI->>Flask: GET /siswa/ai-math-buddy
        Flask->>UI: Render free chat interface

        S->>UI: Ask any math question
        UI->>Flask: POST /api/ai-math-buddy-chat
        Flask->>Flask: Build general tutoring prompt
        Flask->>Gemini: Enhanced math tutoring request
        Gemini-->>Flask: Comprehensive explanation
        
        alt Visualization Helpful
            Flask->>HF: Generate supporting image
            HF-->>Flask: Mathematical illustration
        end
        
        Flask->>Flask: Format response with markdown
        Flask->>UI: Formatted response + visualization
        UI->>S: Display rich educational content
    end

    %% === ERROR HANDLING & FALLBACKS ===
    rect rgb(255, 240, 240)
        Note over S, HF: Error Handling Strategy
        alt Gemini API Error
            Flask->>UI: Friendly error message
            Note over Flask: "Maaf, tutor AI sedang istirahat"
        end
        
        alt HuggingFace Error
            Flask->>Flask: Use text description fallback
            Note over Flask: Amber-colored text visualization
        end
        
        alt Network/Server Error
            UI->>S: "Coba lagi dalam beberapa saat"
        end
    end

    %% === PROGRESS TRACKING ===
    rect rgb(240, 240, 255)
        Note over S, DB: Learning Progress (Future Enhancement)
        Note over Flask: Potential additions:<br/>- Track interaction patterns<br/>- Analyze learning progression<br/>- Adaptive difficulty<br/>- Performance analytics
    end
```