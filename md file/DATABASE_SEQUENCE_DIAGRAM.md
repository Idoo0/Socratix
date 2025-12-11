```mermaid
sequenceDiagram
    participant App as 🌐 Flask App
    participant Conn as 🔗 Connection Manager
    participant DB as 💾 SQLite Database
    participant Tables as 📊 Database Tables

    Note over App, Tables: Socratix Database Operations Flow

    %% === CONNECTION MANAGEMENT ===
    rect rgb(240, 248, 255)
        Note over App, DB: Database Connection Lifecycle
        App->>Conn: get_db()
        alt First Request
            Conn->>DB: sqlite3.connect('socratix.db')
            DB-->>Conn: Database connection
            Conn->>Conn: Set row_factory = sqlite3.Row
            Conn->>App: g._database = connection
        else Existing Connection
            Conn->>App: Return g._database
        end
    end

    %% === AUTHENTICATION OPERATIONS ===
    rect rgb(255, 248, 240)
        Note over App, Tables: User Authentication Flow
        App->>Conn: query_db('SELECT * FROM guru WHERE username=? AND password=?')
        Conn->>DB: Execute SELECT query
        DB->>Tables: guru table lookup
        Tables-->>DB: User record or None
        DB-->>Conn: Query result
        Conn-->>App: sqlite3.Row object or None
        
        alt User Found
            App->>App: session['user_id'] = user['id']
        else User Not Found
            App->>App: Return authentication error
        end
    end

    %% === CLASS MANAGEMENT ===
    rect rgb(248, 255, 248)
        Note over App, Tables: Class & Student Management
        
        App->>App: generate_class_code()
        App->>Conn: execute_db('INSERT INTO kelas (nama_kelas, kode_kelas, id_guru)')
        Conn->>DB: Execute INSERT
        DB->>Tables: Insert into kelas table
        Tables-->>DB: Row inserted
        DB->>DB: COMMIT transaction
        DB-->>Conn: Success
        Conn-->>App: Operation complete

        App->>Conn: execute_db('INSERT INTO siswa (nama_lengkap, username, password)')
        Conn->>DB: Execute INSERT
        alt Username Available
            DB->>Tables: Insert into siswa table
            Tables-->>DB: Student created
            DB-->>Conn: Success
        else Username Conflict
            DB-->>Conn: sqlite3.IntegrityError
            Conn-->>App: Constraint violation
            App->>App: Handle duplicate username
        end
    end

    %% === COMPLEX JOINS FOR SISWA PORTAL ===
    rect rgb(255, 240, 255)
        Note over App, Tables: Advanced Query Operations
        
        Note over App: Context processor for siswa templates
        App->>Conn: Complex JOIN query
        Note over Conn, Tables: SELECT k.*, g.username as guru_username<br/>FROM kelas k<br/>JOIN anggota_kelas ak ON k.id = ak.id_kelas<br/>LEFT JOIN guru g ON k.id_guru = g.id<br/>WHERE ak.id_siswa = ?
        
        Conn->>DB: Execute complex JOIN
        DB->>Tables: Join kelas + anggota_kelas + guru
        Tables-->>DB: Combined result set
        DB-->>Conn: Enriched class data
        Conn-->>App: List of classes with guru info
        
        App->>Conn: query_db('Tugas count query')
        Conn->>DB: COUNT assignments
        DB->>Tables: Count from tugas table
        Tables-->>DB: Assignment statistics
        DB-->>Conn: Count result
        Conn-->>App: Tugas statistics for templates
    end

    %% === AI INTERACTION DATA ===
    rect rgb(240, 255, 255)
        Note over App, Tables: AI Learning Session Management
        
        App->>Conn: query_db('SELECT * FROM tugas WHERE id = ?')
        Conn->>DB: Get assignment details
        DB->>Tables: tugas table lookup
        Tables-->>DB: Assignment data
        DB-->>Conn: Assignment info
        Conn-->>App: Tugas details for AI context

        App->>Conn: query_db('SELECT * FROM soal WHERE id_tugas = ?')
        Conn->>DB: Get questions for assignment
        DB->>Tables: soal table lookup
        Tables-->>DB: Questions list
        DB-->>Conn: Questions data
        Conn-->>App: Soal list for AI prompting

        App->>Conn: execute_db('INSERT INTO pengerjaan (id_siswa, id_tugas, status)')
        Conn->>DB: Track student progress
        DB->>Tables: Insert into pengerjaan table
        Tables-->>DB: Progress recorded
        DB-->>Conn: Success
        Conn-->>App: Progress tracking active
    end

    %% === COMPREHENSIVE VIEWS DATA ===
    rect rgb(255, 248, 255)
        Note over App, Tables: Advanced Reporting Queries
        
        Note over App: /siswa/semua-kelas endpoint
        App->>Conn: Multi-table JOIN query
        Note over Conn, Tables: Complex aggregation:<br/>- All available classes<br/>- Enrollment status<br/>- Assignment counts<br/>- Guru information
        
        Conn->>DB: Execute comprehensive query
        DB->>Tables: Join kelas + anggota_kelas + tugas + guru
        Tables-->>DB: Rich dataset
        DB-->>Conn: Complete class overview
        Conn-->>App: Formatted data for templates

        Note over App: /siswa/semua-tugas endpoint  
        App->>Conn: Cross-class assignment query
        Conn->>DB: Get all assignments across enrolled classes
        DB->>Tables: Complex JOIN with filtering
        Tables-->>DB: All relevant assignments
        DB-->>Conn: Assignment list
        Conn-->>App: Comprehensive tugas data
    end

    %% === CONNECTION CLEANUP ===
    rect rgb(240, 240, 240)
        Note over App, DB: Request Cleanup
        App->>App: @app.teardown_appcontext
        App->>Conn: close_connection()
        Conn->>DB: connection.close()
        DB-->>Conn: Connection closed
        Conn->>App: Cleanup complete
    end

    %% === ERROR HANDLING ===
    rect rgb(255, 240, 240)
        Note over App, Tables: Database Error Management
        alt Constraint Violation
            Tables-->>DB: UNIQUE constraint failed
            DB-->>Conn: sqlite3.IntegrityError
            Conn-->>App: Handle gracefully
            App->>App: User-friendly error message
        end
        
        alt Connection Error
            DB-->>Conn: Connection failed
            Conn-->>App: Database unavailable
            App->>App: System maintenance message
        end
        
        alt Query Error
            DB-->>Conn: SQL syntax/logic error
            Conn-->>App: Query execution failed
            App->>App: Log error + fallback response
        end
    end
```