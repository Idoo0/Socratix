```mermaid
sequenceDiagram
    participant User as 👤 User (Browser)
    participant Flask as 🌐 Flask App
    participant DB as 💾 SQLite Database
    participant Gemini as 🧠 Gemini AI
    participant HF as 🎨 Hugging Face

    Note over User, HF: Socratix Learning Platform - Complete Flow

    %% === LOGIN PROCESS ===
    rect rgb(240, 248, 255)
        Note over User, DB: Authentication Flow
        User->>Flask: GET / (Landing Page)
        Flask->>User: Render index.html (role selection)
        
        User->>Flask: POST /guru/login OR /siswa/login
        Flask->>DB: SELECT * FROM guru/siswa WHERE username=? AND password=?
        DB-->>Flask: User credentials
        alt Valid Credentials
            Flask->>Flask: session['user_id'] = user_id
            Flask->>User: Redirect to dashboard
        else Invalid Credentials
            Flask->>User: Render index.html with error
        end
    end

    %% === GURU DASHBOARD FLOW ===
    rect rgb(255, 248, 240)
        Note over User, DB: Guru Management Flow
        User->>Flask: GET /guru/dashboard
        Flask->>Flask: Check session['guru_id']
        Flask->>DB: SELECT * FROM kelas WHERE id_guru=?
        DB-->>Flask: List of classes
        Flask->>User: Render dashboard_guru.html

        User->>Flask: POST /guru/buat-kelas
        Flask->>Flask: generate_class_code()
        Flask->>DB: INSERT INTO kelas (nama_kelas, kode_kelas, id_guru)
        DB-->>Flask: Class created
        Flask->>User: Redirect to dashboard

        User->>Flask: POST /guru/buat-akun-siswa
        Flask->>DB: INSERT INTO siswa (nama_lengkap, username, password)
        DB-->>Flask: Student account created
        Flask->>User: Redirect to dashboard

        User->>Flask: GET /guru/kelas/{id_kelas}
        Flask->>DB: SELECT * FROM kelas WHERE id=?
        Flask->>DB: SELECT * FROM tugas WHERE id_kelas=?
        DB-->>Flask: Class and assignments data
        Flask->>User: Render kelas_guru.html

        User->>Flask: POST /guru/kelas/{id_kelas}/buat-tugas
        Flask->>DB: INSERT INTO tugas (nama_tugas, deskripsi, id_kelas)
        DB-->>Flask: Assignment created
        Flask->>User: Redirect to class page
    end

    %% === SISWA DASHBOARD FLOW ===
    rect rgb(248, 255, 248)
        Note over User, DB: Student Learning Flow
        User->>Flask: GET /siswa/dashboard
        Flask->>Flask: Check session['siswa_id']
        Flask->>DB: JOIN kelas k, anggota_kelas ak WHERE ak.id_siswa=?
        DB-->>Flask: Enrolled classes
        Flask->>User: Render dashboard_siswa.html

        User->>Flask: GET /siswa/kelas/{id_kelas}
        Flask->>DB: SELECT * FROM kelas WHERE id=?
        Flask->>DB: SELECT * FROM tugas WHERE id_kelas=?
        DB-->>Flask: Class assignments
        Flask->>User: Render kelas_siswa.html

        User->>Flask: POST /siswa/masuk-kelas
        Flask->>DB: SELECT * FROM kelas WHERE kode_kelas=?
        Flask->>DB: INSERT INTO anggota_kelas (id_siswa, id_kelas)
        DB-->>Flask: Student enrolled
        Flask->>User: Redirect to dashboard
    end

    %% === AI TUTORING FLOW (SOCRATIC METHOD) ===
    rect rgb(255, 240, 255)
        Note over User, HF: AI-Powered Learning (Socratic Method)
        User->>Flask: GET /siswa/kerjakan-tugas/{id_tugas}
        Flask->>DB: SELECT * FROM tugas WHERE id=?
        Flask->>DB: SELECT * FROM soal WHERE id_tugas=?
        DB-->>Flask: Assignment and questions
        Flask->>User: Render kerjakan_tugas.html

        User->>Flask: POST /api/socrates-chat
        Note over Flask: Build Socratic Method prompt
        Flask->>Flask: format_markdown_to_html()
        Flask->>Gemini: model.generate_content(socratic_prompt)
        Gemini-->>Flask: AI response with UMPAN_BALIK & VISUALISASI

        alt Visualization Required
            Flask->>Flask: generate_visualization_image(prompt)
            Flask->>HF: text_to_image(prompt, model="Qwen/Qwen-Image")
            HF-->>Flask: Generated image (PIL)
            Flask->>Flask: Convert to base64
        end

        Flask->>Flask: Parse response & format HTML
        Flask->>User: JSON {umpan_balik, visualisasi}
        User->>User: Display formatted response in chat
    end

    %% === AI MATH BUDDY FLOW ===
    rect rgb(240, 255, 255)
        Note over User, HF: Free AI Tutoring (Math Buddy)
        User->>Flask: GET /siswa/ai-math-buddy
        Flask->>User: Render ai_math_buddy.html

        User->>Flask: POST /api/ai-math-buddy-chat
        Flask->>Flask: Build enhanced tutoring prompt
        Flask->>Gemini: model.generate_content(math_buddy_prompt)
        Gemini-->>Flask: AI response

        alt Visualization Needed
            Flask->>HF: text_to_image(visualization_prompt)
            HF-->>Flask: Generated visualization
        end

        Flask->>Flask: format_markdown_to_html(response)
        Flask->>User: JSON {umpan_balik, visualisasi}
    end

    %% === COMPREHENSIVE VIEWS ===
    rect rgb(248, 248, 255)
        Note over User, DB: Comprehensive Learning Views
        User->>Flask: GET /siswa/semua-kelas
        Flask->>DB: Complex JOIN query for all classes
        DB-->>Flask: All available classes with enrollment status
        Flask->>User: Render semua_kelas.html

        User->>Flask: GET /siswa/semua-tugas
        Flask->>DB: Complex JOIN for all assignments
        DB-->>Flask: All assignments across classes
        Flask->>User: Render semua_tugas.html
    end

    %% === ERROR HANDLING & SECURITY ===
    rect rgb(255, 248, 248)
        Note over User, Flask: Security & Error Handling
        alt Session Check Failed
            Flask->>User: Redirect to login
        end
        
        alt Database Error
            Flask->>User: Error message
        end
        
        alt AI API Error
            Flask->>User: Fallback response
        end
    end

    %% === LOGOUT FLOW ===
    rect rgb(240, 240, 240)
        Note over User, Flask: Logout Process
        User->>Flask: GET /guru/logout OR /siswa/logout
        Flask->>Flask: session.clear()
        Flask->>User: Redirect to index
    end
```